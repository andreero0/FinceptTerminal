"""Bounded CLI check using the production config dumper; sanitized results only."""
import concurrent.futures,json,os,pathlib,signal,subprocess,time
BASE=pathlib.Path(__file__).resolve().parent
OUT=pathlib.Path('/Users/kentrologia/Documents/Codex/2026-11-09/i-need-your-help-with-this/work/company-research/provider-probes')
DUMP=BASE.parents[1]/'build/macos-release/tests/research_profile_config'
fixture=BASE/'live-fixture'; run=fixture/'analysis-probe';run.mkdir(parents=True,exist_ok=True)
(fixture/'EVIDENCE.json').write_text(json.dumps({'issuer':'Example domain','ticker':'TEST','test':'research permissions only'}))
ENV=dict(os.environ)
for key in ['CLAUDECODE','CLAUDE_CODE_ENTRYPOINT','CLAUDE_AGENT_SDK_VERSION','FINCEPT_MCP_TOKEN','FINCEPT_COMMUNITY_MCP_TOKEN']:
 ENV.pop(key,None)
ENV['PATH']=str(pathlib.Path.home()/'.local/bin')+':/opt/homebrew/bin:'+ENV.get('PATH','')
def generated(mode,metadata=None):
 p=subprocess.run([str(DUMP),mode,str(pathlib.Path.home())],input=metadata,capture_output=True,env=ENV,timeout=15)
 if p.returncode:raise RuntimeError('Production configuration helper rejected '+mode)
 return json.loads(p.stdout)
prompt='''This is a bounded research-configuration test, not a stock report. Read ../EVIDENCE.json using a read-only file tool. Then make exactly one public-page retrieval through Exa web_fetch_exa for https://example.com, one You.com you-discover call to discover finance capabilities (metadata only: do not call you-finance or you-research), and one Bright Data scrape_as_markdown call for https://example.com. Use only the explicitly approved research tools. Do not read any other local files or private accounts. Do not use ordinary web search or shell for network access. No installs, edits or trades. Report each tool you actually called, success/failure, whether You.com Finance is discoverable, and whether the evidence says TEST. Stop after these three service calls even if any fails. Return a brief factual checklist; do not invent success.'''
def probe(kind):
 start=time.time()
 if kind=='claude':
  config=generated('claude');configpath=OUT/'claude-live-config.json';configpath.write_text(json.dumps({'mcpServers':config['mcpServers']}))
  builtin=['Read','Grep','Glob','WebSearch','WebFetch']
  args=['claude','-p','--output-format','stream-json','--verbose','--permission-mode','dontAsk','--permission-prompts','none','--restricted','--add-dir',str(fixture),'--strict-mcp-config','--mcp-config',str(configpath),'--tools',','.join(builtin),'--allowedTools',','.join(config['allowedTools']+builtin),'--model','claude-opus-5-5','--max-turns','8']
 else:
  listed=subprocess.run(['codex','mcp','list','--json'],cwd=run,env=ENV,capture_output=True,timeout=15)
  if listed.returncode:raise RuntimeError('Could not inspect effective MCP config')
  config=generated('codex',listed.stdout)
  check=subprocess.run(['codex']+config['args']+['mcp','list','--json'],cwd=run,env=ENV,capture_output=True,timeout=15)
  if check.returncode:raise RuntimeError('Isolated Codex metadata check failed')
  enabled=[x['name'] for x in json.loads(check.stdout) if x.get('enabled')]
  if sorted(enabled)!=['research_brightdata','research_exa','research_ydc']:raise RuntimeError('Unexpected enabled MCP services')
  args=['codex','exec','--json','--skip-git-repo-check','-s','read-only','-c','approval_policy="never"']+config['args']+['-']
 process=subprocess.Popen(args,cwd=run,env=ENV,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 timed_out=False
 try:stdout,stderr=process.communicate(prompt.encode(),timeout=240)
 except subprocess.TimeoutExpired:
  timed_out=True;os.killpg(process.pid,signal.SIGTERM)
  try:stdout,stderr=process.communicate(timeout=5)
  except subprocess.TimeoutExpired:os.killpg(process.pid,signal.SIGKILL);stdout,stderr=process.communicate()
 finally:
  try:os.killpg(process.pid,signal.SIGTERM)
  except ProcessLookupError:pass
  process.wait()
 events=[]
 for line in stdout.decode(errors='replace').splitlines():
  try:d=json.loads(line)
  except Exception:continue
  if kind=='claude':
   if d.get('type')=='system' and d.get('subtype')=='init':events.append({k:d.get(k) for k in ['type','subtype','model','tools','mcp_servers','permissionMode']})
   if d.get('type')=='assistant':
    for c in d.get('message',{}).get('content',[]):
     if c.get('type')=='tool_use':events.append({'event':'tool_use','name':c.get('name')})
   if d.get('type')=='result':events.append({k:d.get(k) for k in ['type','subtype','is_error','result','num_turns','permission_denials']})
  else:
   item=d.get('item',{})
   if item.get('type') in ['mcp_tool_call','web_search','command_execution','agent_message']:
    events.append({'event':d.get('type'),'type':item.get('type'),'server':item.get('server'),'tool':item.get('tool'),'status':item.get('status'),'text':item.get('text') if item.get('type')=='agent_message' else None,'error':item.get('error')})
   elif d.get('type') in ['error','turn.failed','turn.completed']:events.append(d)
 result={'agent':kind,'exit_code':process.returncode,'timed_out':timed_out,'elapsed_seconds':round(time.time()-start,1),'events':events,'stderr_bytes':len(stderr),'stdout_bytes':len(stdout),'paid_synthesis_called':False}
 (OUT/(kind+'-live-check.json')).write_text(json.dumps(result,indent=2))
 print(json.dumps({'agent':kind,'exit_code':process.returncode,'timeout':timed_out,'events':len(events),'elapsed':result['elapsed_seconds']}),flush=True)
 return result
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
  for future in [pool.submit(probe,k) for k in ['claude','codex']]:future.result()
