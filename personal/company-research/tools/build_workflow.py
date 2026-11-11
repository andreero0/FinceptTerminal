#!/usr/bin/env python3
"""Build issuer-aware Company Research; no network/model calls or live app changes.
Default output is the source-controlled workflow. Use --output to export elsewhere.
"""
import argparse
import ast
import datetime
import json
from pathlib import Path
import re
import uuid
from runtime_helpers import WORKSPACE_ROOT

HERE=Path(__file__).resolve().parent
NS=uuid.uuid5(uuid.NAMESPACE_URL,'ero-fincept-company-research-2026-11-11-v9-issuer-aware')
COMMON=(HERE/'runtime_helpers.py').read_text()
COLLECTORS=(HERE/'issuer_collectors.py').read_text()
PACKAGE_HELPER=(HERE/'workbench_package.py').read_text().split('\nif __name__=="__main__":',1)[0]


def build_workflow(ticker='ANT', outputs_root=None):
    ticker=str(ticker).strip().upper()
    if not re.fullmatch(r'[A-Z][A-Z0-9.\-]{0,14}',ticker): raise ValueError('Invalid ticker')
    outputs=Path(outputs_root or WORKSPACE_ROOT/'outputs').absolute();nodes=[];edges=[];named={}
    def node(key,typ,name,params=None,x=0,y=0):
        ident=str(uuid.uuid5(NS,'node:'+key));n={'id':ident,'type':typ,'name':name,'type_version':1,'x':x,'y':y,'parameters':params or {},'credentials':{},'disabled':False,'continue_on_fail':False,'retry_on_fail':False,'max_tries':1};nodes.append(n);named[key]=n;return key
    def code(key,name,body,x,y,collectors=False):
        source=COMMON+'\n'+(COLLECTORS+'\n' if collectors else '')+body.strip()+'\n';ast.parse(source)
        return node(key,'utility.code',name,{'language':'python','code':source},x,y)
    def edge(a,b,port='input_0'):
        edges.append({'id':str(uuid.uuid5(NS,'edge:'+str(len(edges)))),'source_node':named[a]['id'],'target_node':named[b]['id'],'source_port':'output_main','target_port':port,'animated':False})
    node('start','trigger.manual','Start company research',x=0,y=300)
    node('ticker','core.set','ENTER TICKER HERE',{'key':'ticker','value':ticker},220,300);edge('start','ticker')
    body=PACKAGE_HELPER+'\n'+'''ticker=str(_input.get("ticker","")).strip().upper()
request=begin_research_request(OUTPUT_ROOT,ticker)
print(json.dumps({"record_kind":"config","ticker":ticker,"symbol":ticker,"request_id":request["request_id"],"started_at":utc_now(),"schema_version":2,"scope":"Issuer-aware public company research; explicit coverage; no trade execution"}))'''.replace('OUTPUT_ROOT',repr(str(outputs)))
    code('config','Bind a fresh research request',body,450,300);edge('ticker','config')
    code('identity','Verify SEC issuer and choose filing route','print(json.dumps(identify_company(_input),ensure_ascii=False))',730,300,True);edge('config','identity')
    first=[('filings','Read annual / registration documents and events','collect_filings',20),('market','Check price, profile and statement availability','collect_market',300),('metrics','Read applicable SEC financial metrics','collect_financial_metrics',580)]
    for key,label,fn,y in first:
        code(key,label,f'print(json.dumps({fn}(_input),ensure_ascii=False))',1030,y,True);edge('identity',key)
    node('batch1','control.merge','Primary company evidence complete',{'mode':'append'},1370,300)
    for i,(key,unused,fn,y) in enumerate(first):edge(key,'batch1','input_'+str(i))
    edge('identity','batch1','input_3')
    code('next_batch','Continue with verified issuer identity','cfg=next((x for x in records(_input) if x.get("record_kind")=="config" and x.get("issuer")),None)\nif not cfg: raise ValueError("Verified issuer identity lost")\nprint(json.dumps(cfg,ensure_ascii=False))',1610,300);edge('batch1','next_batch')
    second=[('news','Discover current news by verified company name','collect_news',20),('macro','Read rates, yield curve and inflation','collect_macro',300),('peers','Discover industry peer candidates','collect_peers',580)]
    for key,label,fn,y in second:
        code(key,label,f'print(json.dumps({fn}(_input),ensure_ascii=False))',1880,y,True);edge('next_batch',key)
    node('batch2','control.merge','News, macro and peer coverage complete',{'mode':'append'},2220,300)
    for i,(key,unused,fn,y) in enumerate(second):edge(key,'batch2','input_'+str(i))
    node('all_sources','control.merge','Combine issuer and research evidence',{'mode':'append'},2470,300)
    edge('batch1','all_sources','input_0');edge('batch2','all_sources','input_1')
    code('assemble','Check meaningful data and archive coverage','print(json.dumps(assemble_collection(_input),ensure_ascii=False))',2740,300,True);edge('all_sources','assemble')
    body=PACKAGE_HELPER+'\n'+'''if not isinstance(_input,dict) or _input.get("record_kind")!="packet": raise ValueError("Missing validated evidence packet")
raw=load_runtime_json(_input["raw_evidence_path"],_input["raw_evidence_sha256"])
compact=load_runtime_json(_input["compact_evidence_path"],_input["compact_evidence_sha256"])
if raw.get("config",{}).get("ticker")!=_input["config"]["ticker"]: raise ValueError("Evidence ticker differs from workflow ticker")
result=create_workbench_package(raw,OUTPUT_ROOT,compact)
print(json.dumps({"record_kind":"collection_result",**result},ensure_ascii=False))'''.replace('OUTPUT_ROOT',repr(str(outputs)))
    code('finalize','Prepare bound company-specific research brief',body,3050,300);edge('assemble','finalize')
    node('research','agent.workbench_research','Research company and save report',{'research_root':str(outputs/'company-research-runs'),'agent':'claude'},3370,300);edge('finalize','research')
    for n in nodes:n.update(typeVersion=n['type_version'],position={'x':n['x'],'y':n['y']},continueOnFail=n['continue_on_fail'],retryOnFail=n['retry_on_fail'],maxTries=n['max_tries'])
    for e in edges:e.update(source=e['source_node'],target=e['target_node'],sourceHandle=e['source_port'],targetHandle=e['target_port'])
    now=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
    workflow={'id':str(NS),'name':'Company Research — Automatic','description':'Enter a ticker, choose Claude or Codex on the final node, Save and Execute. SEC identity drives annual versus registration filing collection. Actual Fincept data, full primary filings, company news, macro and peers are archived with honest availability. Scoped live Fincept resources, YDC Finance, Exa and Bright Data fill relevant gaps. Valuation requires sourced inputs and independently reproducible arithmetic. No trades.',
      'status':'draft','static_data':{'execution_mode':'paper','artifact_version':9,'execution_verified':False,'source_concurrency_max':3,'user_input_node_id':named['ticker']['id'],'build_notes':'Requires public-research-v2 and the complete-company-research native/backend update. Source absence is classified separately from transport/parser failure. No earlier package or issuer is substituted. Full text may be bounded and must disclose remaining pages; automatic research must verify relevant source coverage and valuation inputs. Other agents can use the portable brief; native automatic adapters remain Claude/Codex.'},'nodes':nodes,'edges':edges,'created_at':now,'updated_at':now}
    return workflow,{k:{'id':v['id'],'name':v['name'],'type':v['type']} for k,v in named.items()}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--ticker',default='ANT');parser.add_argument('--output',type=Path,default=HERE.parent/'Company-Research.workflow.json');parser.add_argument('--outputs-root',type=Path,default=WORKSPACE_ROOT/'outputs');parser.add_argument('--node-map',type=Path,default=HERE/'node-map.json');args=parser.parse_args()
    workflow,node_map=build_workflow(args.ticker,args.outputs_root)
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(workflow,ensure_ascii=False,indent=2)+'\n');args.node_map.write_text(json.dumps(node_map,indent=2)+'\n')
    print(json.dumps({'path':str(args.output),'workflow_id':workflow['id'],'nodes':len(workflow['nodes']),'edges':len(workflow['edges']),'live_execution_verified':False}))

if __name__=='__main__': main()
