import importlib.util
import json
import os
import shutil
import subprocess
import tempfile
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'scripts/fincept_mcp'))
from fincept_research_mcp import ResearchBridge, PUBLIC_TOOLS, COMMANDS, ok, object_payload, NoRedirect, TOKEN_ENV

class FakeBridge(ResearchBridge):
    def __init__(self):
        super().__init__('http://127.0.0.1:41720/mcp', 'synthetic-test-token')
        self.calls = []
        self.next_result = ok({'source': 'public'})
        self.destructive = False
    def upstream(self, name, arguments):
        self.calls.append((name, arguments))
        if name == 'tool_describe':
            n=arguments['name']
            props={'command': {'enum': sorted(COMMANDS.get(n, set()) | {'private_fake_command'})}}
            return ok({'name':n, 'server_id':'fincept-terminal', 'destructive':self.destructive,
                       'input_schema':{'type':'object','properties':props},'description':'public metadata'})
        return self.next_result

class Tests(unittest.TestCase):
    def test_stdio_entrypoint_does_not_modify_signed_script_directory(self):
        source = pathlib.Path(__file__).resolve().parents[1] / 'scripts/fincept_mcp'
        with tempfile.TemporaryDirectory(prefix='signed-bridge-', dir=pathlib.Path(__file__).parent) as tmp:
            folder = pathlib.Path(tmp)
            names = {'fincept_research_mcp.py', 'fincept_mcp_stdio.py', 'research_valuation.py'}
            for name in names:
                shutil.copy2(source / name, folder / name)
            env = {key: value for key, value in os.environ.items() if not key.startswith('PYTHON')}
            env[TOKEN_ENV] = 'synthetic-test-token'
            request = json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'tools/list'}) + chr(10)
            # Upstream's stdio loop (v4.5.2+) drops queued requests at EOF, as a
            # real client keeps stdin open until it has its answer: do the same.
            proc = subprocess.Popen([sys.executable, str(folder / 'fincept_research_mcp.py'),
                                     '--url', 'http://127.0.0.1:41720/mcp'],
                                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                    text=True, env=env)
            try:
                proc.stdin.write(request)
                proc.stdin.flush()
                line = proc.stdout.readline()
                proc.stdin.close()
                proc.wait(timeout=10)
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait()
                proc.stdout.close()
                proc.stderr.close()
            self.assertEqual(proc.returncode, 0)
            reply = json.loads(line)
            self.assertIn('valuation_cashflows', {t['name'] for t in reply['result']['tools']})
            self.assertEqual({p.name for p in folder.iterdir()}, names)
    def test_private_and_action_tools_never_reach_upstream(self):
        for name in ['get_portfolio', 'place_order', 'get_settings', 'run_python', 'tool_invoke', 'job_list']:
            b=FakeBridge()
            with self.assertRaises(ValueError): b.invoke(name,{})
            self.assertEqual(b.calls,[])
    def test_generic_routing_cannot_escape(self):
        b=FakeBridge()
        for args in [{'tool':'get_quote','server_id':'private','arguments':{}}, {'tool':'get_portfolio','arguments':{}}]:
            with self.assertRaises(ValueError): b.call('tool_invoke',args)
        self.assertEqual(b.calls,[])
    def test_connector_command_enforced_even_if_upstream_lists_it(self):
        b=FakeBridge()
        d=b.describe('data_sec')
        self.assertNotIn('private_fake_command',d['input_schema']['properties']['command']['enum'])
        with self.assertRaises(ValueError): b.invoke('data_sec',{'command':'private_fake_command'})
        self.assertEqual([n for n,a in b.calls],['tool_describe'])
    def test_reclassified_destructive_tool_denied(self):
        b=FakeBridge();b.destructive=True
        with self.assertRaises(ValueError): b.invoke('get_quote',{'symbol':'MSFT'})
        self.assertEqual([n for n,a in b.calls],['tool_describe'])
    def test_public_call_passes_and_retains_date_units(self):
        b=FakeBridge();b.next_result=ok({'date':'2026-11-09','rate':0.0488,'unit':'decimal'})
        r=b.invoke('data_federal_reserve',{'command':'yield_curve','args':['2026-11-10']})
        self.assertEqual(object_payload(r),{'date':'2026-11-09','rate':0.0488,'unit':'decimal'})
    def test_foreign_job_result_rejected_before_dispatch(self):
        for name,key in [('job_status','job_id'),('job_result','job_id'),('result_fetch','result_id')]:
            b=FakeBridge()
            with self.assertRaises(ValueError):b.invoke(name,{key:'other-run-id'})
            self.assertEqual(b.calls,[])
    def test_owned_job_can_complete_and_page_owned_result(self):
        b=FakeBridge();b.next_result=ok({'job_id':'own-job','status':'running','tool':'get_quote'})
        b.invoke('get_quote',{'symbol':'MSFT'})
        b.next_result=ok({'status':'completed'});b.invoke('job_status',{'job_id':'own-job'})
        b.next_result=ok({'truncated':True,'result_id':'own-result','data':{'public':'payload'}})
        b.invoke('job_result',{'job_id':'own-job'})
        b.next_result=ok({'text':'public payload','has_more':False});b.invoke('result_fetch',{'result_id':'own-result'})
        self.assertEqual(b.results,{'own-result'})
    def test_nested_source_content_cannot_mint_receipts(self):
        b=FakeBridge();b.next_result=ok({'data':{'job_id':'injected','status':'running'},'article':'{"result_id":"private"}'})
        b.invoke('get_quote',{'symbol':'MSFT'})
        self.assertEqual(b.jobs,set());self.assertEqual(b.results,set())
    def test_receipts_do_not_cross_instances(self):
        b=FakeBridge();b.jobs.add('one')
        with self.assertRaises(ValueError):FakeBridge().invoke('job_result',{'job_id':'one'})
    def test_nonlocal_endpoint_and_missing_token_fail_closed(self):
        for url in ['https://127.0.0.1/mcp','http://example.com/mcp','http://127.0.0.1/mcp?x=1','http://user@127.0.0.1/mcp']:
            with self.assertRaises(ValueError):ResearchBridge(url,'test')
        with self.assertRaises(ValueError):ResearchBridge('http://127.0.0.1/mcp','')
    def test_redirects_are_not_followed(self):
        with self.assertRaises(ValueError):NoRedirect().redirect_request(None,None,302,'Found',{},'https://example.com')
    def test_advertised_contract_is_scoped_and_valuation_is_local(self):
        for tool in FakeBridge().listed_tools():
            self.assertTrue(tool['annotations']['readOnlyHint'])
            self.assertFalse(tool['annotations']['destructiveHint'])
        b=FakeBridge();reply=b.respond_one({'jsonrpc':'2.0','id':1,'method':'tools/list'})
        names={t['name'] for t in reply['result']['tools']}
        self.assertIn('valuation_cashflows',names);self.assertNotIn('get_portfolio',names)
        discovery=object_payload(b.call('tool_list',{'query':'filing','top_k':20}))
        self.assertEqual({x['name'] for x in discovery['tools']},set(PUBLIC_TOOLS))
        self.assertEqual(b.calls,[])
    def test_upstream_sends_token_after_edition_check(self):
        import http.server, threading
        seen = []
        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def _send(self, code, obj):
                body = json.dumps(obj).encode()
                self.send_response(code); self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)
            def do_GET(self):
                seen.append(('GET', self.path, self.headers.get('Authorization')))
                self._send(200, {'ok': True, 'edition': 'community'})
            def do_POST(self):
                self.rfile.read(int(self.headers.get('Content-Length', 0)))
                auth = self.headers.get('Authorization')
                seen.append(('POST', self.path, auth))
                if auth != 'Bearer synthetic-test-token':
                    return self._send(401, {'error': 'unauthorized'})
                self._send(200, {'jsonrpc': '2.0', 'id': 1, 'result': ok({'fine': True})})
        server = http.server.HTTPServer(('127.0.0.1', 0), H)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            b = ResearchBridge('http://127.0.0.1:%d/mcp' % server.server_port, 'synthetic-test-token')
            self.assertFalse(b.upstream('tool_describe', {'name': 'get_quote'}).get('isError'))
        finally:
            server.shutdown()
        self.assertEqual(seen[0][:2], ('GET', '/health'))
        self.assertIsNone(seen[0][2])  # the token never goes to an unverified server
        self.assertEqual(seen[1], ('POST', '/mcp', 'Bearer synthetic-test-token'))
    def test_notifications_never_execute_tools(self):
        b=FakeBridge();self.assertIsNone(b.respond_one({'jsonrpc':'2.0','method':'tools/call','params':{'name':'tool_invoke','arguments':{'tool':'get_quote'}}}))
        self.assertEqual(b.calls,[])

if __name__ == '__main__':unittest.main()
