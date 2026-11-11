"""Offline issuer/semantic/route regressions. No live sources, models or app writes."""
import copy
import contextlib
import io
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import uuid
import build_workflow
import issuer_collectors as c
import runtime_helpers as runtime
import workbench_package as package

HERE=Path(__file__).resolve().parent


def filing(form='S-1/A',day='2026-11-10',accession='0000001234-26-000002'):
    return {'form':form,'filed':day,'accession':accession,'url':'https://www.sec.gov/Archives/edgar/data/1234/'+accession.replace('-','')+'/issuer.htm'}


def profile(rows=None):
    return {'success':True,'data':{'ticker':'TEST','name':'Example Public Benefit Company','cik':1234,'filings':rows or [filing(),filing('S-1','2026-10-01','0000001234-26-000001')]}}


class Collectors(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(dir=HERE,prefix='collector-check-');self.root=Path(self.temp.name)
        self.previous=(runtime.WORKSPACE_ROOT,runtime.RUNTIME_ROOT,runtime.LATEST_EVIDENCE_PATH)
        runtime.WORKSPACE_ROOT=self.root;runtime.RUNTIME_ROOT=self.root/'runtime';runtime.LATEST_EVIDENCE_PATH=self.root/'outputs/Latest.json'
        for name in ['save_runtime_json','hydrate_source','records','utc_now','annual_calculations','compact_source','save_latest_evidence']:setattr(c,name,getattr(runtime,name))
        self.cfg={'record_kind':'config','ticker':'TEST','request_id':str(uuid.uuid4())}
        self.identified=c.identify_company(self.cfg,lambda *unused:profile())
    def tearDown(self):
        runtime.WORKSPACE_ROOT,runtime.RUNTIME_ROOT,runtime.LATEST_EVIDENCE_PATH=self.previous;self.temp.cleanup()
    def sources(self,bundle):return {s['source_id']:s for s in bundle['sources']}
    def test_registration_routes_by_identity_not_quote(self):
        issuer=self.identified['issuer'];self.assertEqual(issuer['reporting_regime'],'registration');self.assertEqual(issuer['listing_status'],'unverified')
        primary,secondary,extras=c.filing_plan(issuer);self.assertEqual(primary['form'],'S-1/A');self.assertEqual(secondary['form'],'S-1')
        calls=[]
        metrics=self.sources(c.collect_financial_metrics(self.identified,lambda *a:calls.append(a)))
        self.assertEqual(metrics['S04']['availability'],'not_applicable');self.assertFalse(calls)
    def test_identity_conflicts_stop(self):
        for key,val in [('ticker','WRONG'),('cik',9999),('name','N/A')]:
            bad=profile();bad['data'][key]=val
            with self.assertRaises(ValueError):c.identify_company(self.cfg,lambda *unused:bad)
        bad=profile();bad['data']['filings'][0]['url']='https://evil.example/document';bad['data']['filings']=bad['data']['filings'][:1]
        with self.assertRaises(ValueError):c.identify_company(self.cfg,lambda *unused:bad)
    def test_filing_index_is_not_full_primary_document(self):
        row=filing();row['url']=row['url'].rsplit('/',1)[0]+'/'+row['accession']+'-index.htm'
        self.assertIsNone(c.validate_filing(row,1234))
    def test_periodic_amendment_retains_new_quarter(self):
        issuer={**self.identified['issuer'],'reporting_regime':'periodic','filings':[filing('10-Q','2026-11-10'),filing('10-K/A','2026-10-20','0000001234-26-000004'),filing('10-K','2026-10-01','0000001234-26-000003')]}
        primary,secondary,extras=c.filing_plan(issuer)
        self.assertEqual(primary['form'],'10-K/A');self.assertEqual(secondary['form'],'10-K');self.assertEqual(extras[0]['form'],'10-Q')
    def test_null_profile_and_empty_tables_are_empty(self):
        raw={'symbol':'TEST','income_statement':{},'balance_sheet':{},'cash_flow':{}}
        bundle=self.sources(c.collect_market(self.identified,lambda *a:raw,lambda t:{'symbol':t,'currency':'USD','financialCurrency':'USD','longName':'N/A'}))
        self.assertEqual(bundle['S01']['availability'],'unavailable')
        self.assertEqual(bundle['S02']['availability'],'empty');self.assertEqual(bundle['S03']['availability'],'empty')
        self.assertFalse(any(s['usable'] for s in bundle.values()))
        legacy=runtime.source_envelope({'symbol':'TEST','company_name':'N/A','currency':'USD','timestamp':3},'S02','profile','test')
        self.assertEqual(legacy['status'],'empty')
    def test_quote_without_observation_time_is_partial(self):
        bundle=self.sources(c.collect_market(self.identified,lambda *a:{},lambda t:{'symbol':t,'regularMarketPrice':10}))
        self.assertEqual(bundle['S01']['availability'],'partial');self.assertIsNone(runtime.source_data(bundle['S01'])['market_timestamp'])
    def test_news_uses_company_name_and_empty_discovery_not_success(self):
        calls=[]
        def call(*args):calls.append(args);return {'success':True,'query':'Example','data':[],'count':0}
        result=self.sources(c.collect_news(self.identified,call))['S07']
        self.assertEqual(calls[0][1][1],'Example Public Benefit Company');self.assertEqual(result['availability'],'empty')
        result=self.sources(c.collect_peers(self.identified,lambda *a:{'success':True,'symbol':'TEST','industry':'Tech','peers':[]}))['S11']
        self.assertEqual(result['availability'],'empty')
    def test_macro_requires_numeric_observation_not_metadata(self):
        for raw in [{'success':True,'data':[{'date':'2026-11-01','rate':None}]},{'series':'CPI','count':1,'data':[{'date':'2026-11-01','value':None,'prior_year_value':300}]}]:
            sources=self.sources(c.collect_macro(self.identified,lambda *a:raw));self.assertTrue(all(x['availability']=='empty' for x in sources.values()))
        self.assertTrue(c._macro_has_observations({'data':[{'date':'2026-11-01','value':0}],'series':'CPI'}))
    def test_full_filing_exact_binding_hash_and_paging(self):
        text='Meaningful audited statement rows with tables and notes. '*40
        digest=hashlib.sha256(text.encode()).hexdigest();row=filing();issuer=self.identified['issuer']
        def response(offset):return {'success':True,'data':{'cik':1234,'accession_number':row['accession'],'url':row['url'],'text':text[:1100] if offset==0 else text[offset:],'offset':offset,'text_sha256':digest,'total_characters':len(text),'has_more':offset==0}}
        output=c.fetch_filing(row,issuer,lambda script,args,timeout:response(args[1]));self.assertTrue(output['data']['complete']);self.assertEqual(output['data']['text'],text)
        bad=response(0);bad['data']['cik']=2222
        self.assertFalse(c.fetch_filing(row,issuer,lambda *a:bad)['success'])
        bad=response(0);bad['data'].update(text='Filing content download would be implemented here')
        self.assertFalse(c.fetch_filing(row,issuer,lambda *a:bad)['success'])
        bad=response(0);bad['data']['text_sha256']='0'*64
        output=c.fetch_filing(row,issuer,lambda *a:bad);self.assertFalse(output.get('data',{}).get('complete',False))
    def test_assembly_preserves_states_and_hard_limit(self):
        missing=c.collect_market(self.identified,lambda *a:{},lambda t:{})
        package_record=c.assemble_collection([self.identified,missing]);raw=runtime.load_runtime_json(package_record['raw_evidence_path'])
        self.assertEqual(package_record['returned_count'],2)
        self.assertTrue(all(s['availability'] in c.SOURCE_STATES for s in raw['sources']))
        old=c.MAX_EVIDENCE_BYTES;c.MAX_EVIDENCE_BYTES=1
        try:
            with self.assertRaisesRegex(ValueError,'28 MiB'):c.assemble_collection([self.identified,missing])
        finally:c.MAX_EVIDENCE_BYTES=old
    def test_graph_keeps_visible_groups_and_bound_automatic_handoff(self):
        workflow,mapping=build_workflow.build_workflow('MU',self.root/'outputs')
        self.assertEqual(workflow['static_data']['artifact_version'],9)
        self.assertEqual(workflow['static_data']['source_concurrency_max'],3)
        self.assertTrue({'identity','filings','market','metrics','news','macro','peers','assemble','research'}<=set(mapping))
        nodes={n['id']:n for n in workflow['nodes']}
        self.assertEqual(nodes[mapping['ticker']['id']]['parameters']['value'],'MU')
        self.assertEqual(nodes[mapping['research']['id']]['type'],'agent.workbench_research')
        self.assertFalse(any(n['continue_on_fail'] for n in workflow['nodes']))
        for n in workflow['nodes']:
            if n['type']=='utility.code':compile(n['parameters']['code'],n['name'],'exec')
    def test_entire_graph_executes_with_expected_absences(self):
        workflow,mapping=build_workflow.build_workflow('TEST',self.root/'outputs')
        nodes={n['id']:n for n in workflow['nodes']};results={}
        def fake(script,args,timeout):
            if script=='edgar':return profile()
            if script=='sec_filing_content.py':
                row=next(x for x in profile()['data']['filings'] if x['url']==args[0]);text='Audited statements and full disclosure text. '*40
                return {'success':True,'data':{'cik':1234,'accession_number':row['accession'],'url':row['url'],'text':text,'text_sha256':hashlib.sha256(text.encode()).hexdigest(),'total_characters':len(text),'has_more':False}}
            return {'success':False,'availability':'unavailable','error':'Offline expected absence'}
        for node in workflow['nodes']:
            incoming=[results[e['source_node']] for e in workflow['edges'] if e['target_node']==node['id']]
            kind=node['type'];key=next(k for k,v in mapping.items() if v['id']==node['id'])
            if kind=='trigger.manual':result={}
            elif kind=='core.set':result={'ticker':'TEST'}
            elif kind=='control.merge':result=incoming
            elif kind=='agent.workbench_research':
                self.assertEqual(incoming[0]['handoff_status'],'ready');result={'native_run_not_invoked':True}
            else:
                code=node['parameters']['code'];prefix=build_workflow.COMMON+'\n';tail=code[len(prefix):]
                for helper in [build_workflow.COLLECTORS,build_workflow.PACKAGE_HELPER]:
                    if tail.startswith(helper+'\n'):prefix+=helper+'\n';tail=tail[len(helper)+1:];break
                env={'_input':incoming[0]};exec(compile(prefix,key+' definitions','exec'),env)
                env.update(WORKSPACE_ROOT=self.root,RUNTIME_ROOT=self.root/'runtime',LATEST_EVIDENCE_PATH=self.root/'outputs/Latest.json')
                for fn in ['identify_company','collect_filings','collect_financial_metrics','collect_news','collect_macro','collect_peers']:
                    if fn in env:env[fn].__defaults__=(fake,)
                if 'collect_market' in env:env['collect_market'].__defaults__=(fake,lambda ticker:{})
                out=io.StringIO()
                with contextlib.redirect_stdout(out):exec(compile(tail,key+' body','exec'),env)
                result=json.loads(out.getvalue())
            results[node['id']]=result
        final=results[mapping['finalize']['id']];self.assertEqual(final['usable_source_count'],4)
        evidence=json.loads(Path(final['evidence_path']).read_text());self.assertEqual(len(evidence['sources']),14)
        self.assertEqual(evidence['config']['issuer']['cik'],1234)
        self.assertEqual(package.verify_current_research(Path(final['workdir']))['ticker'],'TEST')

    def test_registration_package_has_bound_identity_v2_brief(self):
        request=package.begin_research_request(self.root/'outputs','TEST');cfg=copy.deepcopy(self.identified);cfg['request_id']=request['request_id']
        raw={'config':cfg,'assembled_at':runtime.utc_now(),'sources':[runtime.hydrate_source(s) for s in cfg['identity_sources']]}
        result=package.create_workbench_package(raw,self.root/'outputs');brief=package.verify_current_research(Path(result['workdir']))['research_brief']
        self.assertIn('Example Public Benefit Company',brief);self.assertIn('public-research-v2',brief);self.assertIn('valuation_cashflows',brief);self.assertLess(len(brief),20000)

if __name__=='__main__':unittest.main()
