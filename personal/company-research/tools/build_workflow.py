#!/usr/bin/env python3
"""Build the importable Fincept workflow. Does not run the workflow or call services."""
import ast
import datetime
import json
from pathlib import Path
import re
import uuid
from runtime_helpers import WORKSPACE_ROOT

HERE = Path(__file__).resolve().parent
WORKSPACE = WORKSPACE_ROOT
OUTPUTS = WORKSPACE / "outputs"
COMMON = (HERE / "runtime_helpers.py").read_text()
PACKAGE_HELPER = (HERE / "workbench_package.py").read_text().split('\nif __name__=="__main__":',1)[0]
NS = uuid.uuid5(uuid.NAMESPACE_URL, "ero-fincept-company-research-2026-11-11-ui-v8-research-agents")
latest_evidence = OUTPUTS / "Latest-Company-Evidence.json"
DEFAULT_TICKER = json.loads(latest_evidence.read_text()).get("config", {}).get("ticker", "MU") if latest_evidence.exists() else "MU"
if not re.fullmatch(r"[A-Z][A-Z0-9.\-]{0,14}", DEFAULT_TICKER):
    raise ValueError("The saved ticker is invalid; refusing to substitute another company.")
NODES, EDGES = [], []
NAMED = {}


def node(key, typ, name, params=None, x=0, y=0):
    ident = str(uuid.uuid5(NS, "node:" + key))
    value = {"id": ident, "type": typ, "name": name, "type_version": 1, "x": x, "y": y,
             "parameters": params or {}, "credentials": {}, "disabled": False,
             "continue_on_fail": False, "retry_on_fail": False, "max_tries": 1}
    NODES.append(value)
    NAMED[key] = value
    return key


def code(key, name, body, x=0, y=0, helpers=True):
    source = (COMMON + "\n\n" if helpers else "") + body.strip() + "\n"
    ast.parse(source)
    return node(key, "utility.code", name, {"language": "python", "code": source}, x, y)


def edge(source, target, source_port="output_main", target_port="input_0"):
    index = len(EDGES)
    EDGES.append({"id": str(uuid.uuid5(NS, "edge:" + str(index))),
                  "source_node": NAMED[source]["id"], "target_node": NAMED[target]["id"],
                  "source_port": source_port, "target_port": target_port, "animated": False})


def caught(source, key, name, body, x, y):
    handler = node(key + "_catch", "control.error_handler", name + " — catch failure", x=x, y=y)
    edge(source, handler)
    envelope = code(key, name, body, x+250, y)
    edge(handler, envelope, "output_success")
    edge(handler, envelope, "output_error")
    return envelope


node("start", "trigger.manual", "Start company research", x=0, y=260)
node("ticker", "core.set", "ENTER TICKER HERE", {"key": "ticker", "value": DEFAULT_TICKER}, 220, 260)
edge("start", "ticker")
code("config", "Start this ticker's collection", PACKAGE_HELPER + '\n' + '''
ticker = str(_input.get("ticker", "")).strip().upper()
request = begin_research_request(WORKSPACE_ROOT / "outputs", ticker)
if not re.fullmatch(r"[A-Z][A-Z0-9.\\-]{0,14}", ticker):
    raise ValueError("Enter a US-listed company ticker such as MU or BRK-B. This workflow's SEC sections target 10-K/10-Q filers.")
print(json.dumps({"record_kind":"config", "ticker":ticker, "symbol":ticker, "request_id":request["request_id"], "started_at":utc_now(),
 "scope":"US 10-K/10-Q company research; partial coverage permitted; no trade execution", "schema_version":1}))
''', 440, 260)
edge("ticker", "config")

SOURCES = [
    ("S01", "Regular-session quote and provider market time", "yahoo_regular_quote", {}, None),
    ("S02", "Company overview and reported valuation fields", "market.get_fundamentals", {"symbol":"={{$input.symbol}}", "type":"overview"}, None),
    ("S03", "Multi-period financial statement tables", "market.get_fundamentals", {"symbol":"={{$input.symbol}}", "type":"income"}, None),
    ("S04", "SEC annual and quarterly key metrics", "edgar_key_financials", {}, None),
    ("S05", "Latest 10-K business, risks, MD&A and controls", "edgar_10k_sections", {"sections":"business,risk_factors,mda,financials,controls"}, {"business":"business", "risk_factors":"risk_factors", "mda":"management_discussion", "financials":"financials", "controls":"controls_procedures"}),
    ("S06", "Latest 10-Q MD&A and risk factors", "edgar_10q_sections", {"sections":"part_i_item_2,part_ii_item_1a"}, {"part_i_item_2":"part_i_item_2", "part_ii_item_1a":"part_ii_item_1a"}),
    ("S07", "Dated company-news headlines — last 30 days", "google_news_rss", {}, None),
    ("S08", "Recent SEC filing index — up to 10 filings", "market.sec_filings", {"symbol":"={{$input.symbol}}", "filing_type":"all", "limit":10}, None),
    ("S09", "Latest 8-K text — returned excerpt", "edgar_8k_full_text", {"max_length":50000}, None),
]

EDGAR_COMMANDS = {
 "S04":["research_financials"],
 "S05":["10k_sections","business","risk_factors","mda","financials","controls"],
 "S06":["10q_sections","part_i_item_2","part_ii_item_1a"],
 "S09":["8k_full_text","50000"],
}
EDGAR_READER = '''
import hashlib, json, re, subprocess, sys, uuid
from pathlib import Path
ticker=str(_input.get("ticker") or _input.get("symbol") or "").strip().upper()
if not re.fullmatch(r"[A-Z][A-Z0-9.\\-]{0,14}",ticker): raise ValueError("A valid US company ticker is required.")
scripts=Path("/Applications/FinceptTerminal.app/Contents/Resources/scripts")
if not (scripts/"mcp/edgar/main.py").is_file(): raise RuntimeError("Installed Fincept SEC reader is missing.")
command,*extra=COMMAND_ARGS
try:
    completed=subprocess.run([sys.executable,"-m","mcp.edgar.main",command,ticker,*extra],cwd=str(scripts),capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=100,check=False)
except subprocess.TimeoutExpired:
    raise RuntimeError("SEC "+command+" retrieval exceeded 100 seconds.") from None
payload=None
for line in reversed(completed.stdout.splitlines()):
    try: candidate=json.loads(line)
    except (ValueError,TypeError): continue
    if isinstance(candidate,dict) and ("success" in candidate or "error" in candidate):
        payload=candidate
        break
if payload is None: raise RuntimeError("SEC "+command+" reader returned no usable JSON (exit "+str(completed.returncode)+").")
if completed.returncode!=0 and not payload.get("error"):
    payload={"success":False,"error":"SEC reader exited with code "+str(completed.returncode),"partial_payload":payload}
runtime=Path(RUNTIME_PATH)
runtime.mkdir(parents=True,exist_ok=True)
if not runtime.resolve().is_relative_to(Path(WORKSPACE_PATH).resolve()): raise RuntimeError("Evidence directory left the workspace.")
encoded=json.dumps(payload,ensure_ascii=False,allow_nan=False).encode("utf-8")
raw_path=runtime/(SOURCE_ID+"_"+uuid.uuid4().hex+".json")
with raw_path.open("xb") as handle: handle.write(encoded)
print(json.dumps({"record_kind":"raw_source_file","raw_path":str(raw_path),"raw_bytes":len(encoded),"raw_sha256":hashlib.sha256(encoded).hexdigest(),"response":"SEC "+command+" evidence retrieved and saved locally ("+str(len(encoded))+" bytes)."}))
'''

gates = ["config"]
for group in range(3):
    ybase = group * 1000
    gate = gates[group]
    merge = node("batch"+str(group+1), "control.merge", "Batch " + str(group+1) + " complete", {"mode":"append"}, 1850, ybase+280)
    edge(gate, merge, target_port="input_3")
    for offset, (sid, label, tool, params, requested) in enumerate(SOURCES[group*3:group*3+3]):
        y = ybase + offset*290
        if sid in ("S01","S07"):
            filename="quote_reader.py" if sid=="S01" else "news_reader.py"
            fetch=code(sid+"_fetch",sid+" · "+label,(HERE/filename).read_text(),850,y)
            edge(gate,fetch)
        elif tool.startswith("market."):
            fetch = node(sid+"_fetch", tool, sid + " · " + label, params, 850, y)
            edge(gate, fetch)
        else:
            reader=EDGAR_READER.replace("COMMAND_ARGS",repr(EDGAR_COMMANDS[sid])).replace("RUNTIME_PATH",repr(str(HERE/"runtime"))).replace("WORKSPACE_PATH",repr(str(WORKSPACE))).replace("SOURCE_ID",repr(sid))
            fetch = code(sid+"_fetch", sid + " · " + label, reader,850,y,helpers=False)
            edge(gate, fetch)
        normalize = 'result = source_envelope(_input, ' + repr(sid) + ', ' + repr(label) + ', ' + repr(tool) + ', ' + repr(requested) + ')\n'
        if sid in EDGAR_COMMANDS:
            normalize += 'result["retrieval_backend"] = "Installed Fincept EDGAR Python reader; fixed command, no shell; 100-second timeout"\n'
        if sid=="S01":
            normalize += 'result["timestamp_semantics"] = "regularMarketTime is provider-reported regular-session quote time; retrieved_at is retrieval time. Market cap has no independent timestamp."\n'
        if sid in ("S02","S03"):
            normalize += 'result["timestamp_semantics"] = "This adapter timestamp is retrieval time, not a verified exchange quote time or statement publication time."\n'
        if sid == "S03":
            normalize += '''body = unwrap(source_data(result))
missing = [key for key in ("income_statement","balance_sheet","cash_flow") if not isinstance(body,dict) or not body.get(key)]
if missing:
    result["missing_statement_tables"] = missing
    if result["status"] == "returned": result["status"] = "partial"
'''
        if sid == "S09":
            normalize += 'result["retrieval_limit_chars"] = 50000\nresult["coverage_note"] = "Latest 8-K only; text retrieval limit applies. Exhibits are not separately fetched."\n'
        if sid=="S07":
            normalize += '''body=unwrap(source_data(result))
if result["status"]!="error" and (not isinstance(body,dict) or not body.get("articles")):
    result["status"]="empty"
result["coverage_note"]="Up to 15 dated Google News RSS headlines within 30 days; article bodies are not retrieved."
'''
        normalize += 'result["response"] = result["source_id"]+" · "+result["name"]+": "+result["status"]+"; evidence stored locally."\n'
        normalize += 'print(json.dumps(result, ensure_ascii=False))'
        env = caught(fetch, sid+"_envelope", sid+" · Evidence + coverage", normalize, 1120, y)
        edge(env, merge, target_port="input_"+str(offset))
    if group < 2:
        nextgate = code("gate"+str(group+2), "Begin batch "+str(group+2)+" after prior batch", '''
cfg = find_record(_input, "config")
if not cfg: raise ValueError("Workflow configuration was lost before next batch.")
overview=next((r for r in records(_input) if r.get("source_id")=="S02"),None)
if overview:
    body=unwrap(source_data(overview))
    if isinstance(body,dict) and isinstance(body.get("company_name"),str):
        cfg={**cfg,"company_name":body["company_name"][:250]}
print(json.dumps(cfg))
''', 440, ybase+1260)
        edge(merge, nextgate)
        gates.append(nextgate)

node("all_sources", "control.merge", "All nine sources + configuration", {"mode":"append"}, 2150, 1260)
for i in range(3): edge("batch"+str(i+1), "all_sources", target_port="input_"+str(i))
edge("config", "all_sources", target_port="input_3")

ASSEMBLE = '''
cfg = find_record(_input, "config")
if not cfg: raise ValueError("Missing research configuration.")
source_map = {x["source_id"]: x for x in records(_input) if x.get("record_kind") == "source"}
sources = [hydrate_source(source_map[key]) for key in sorted(source_map)]
budgets = {"S01":4500,"S02":6500,"S03":14000,"S04":14000,"S05":24000,"S06":11000,"S07":10000,"S08":9000,"S09":8000}
compact = [compact_source(s, budgets[s["source_id"]]) for s in sources]
calculations = annual_calculations(sources)
limitations = [
 "Calculated ratios have passed arithmetic/date/unit checks only. Consolidated versus component accounting concepts and company-adjusted definitions must be reconciled with primary statements before use.",
 "Coverage is the returned evidence only, not an exhaustive company investigation.",
 "Annual financials section is requested but the installed EDGAR section extractor does not implement it; complete footnotes/auditor report are not established.",
 "Latest quarterly filing can be older than the latest annual report. Quarterly cash flow can be YTD.",
 "Up to 15 Google News RSS headlines from the last 30 days and 10 filing-index entries. News bodies are not fetched; headlines are discovery leads, not verified full reporting. Filing-index entries are not read full texts.",
 "Only the latest 8-K text is requested, capped at 50000 characters; linked exhibits are not separately retrieved.",
 "Independent peers, industry operating data, proxy/governance review, complete commitments/footnotes, earnings-call transcript and portfolio suitability are not established.",
 "No forecast assumptions are supplied; no defensible intrinsic fair value, trade trigger or position size is calculated.",
 "Retrieval timestamp is not a market quote timestamp, publication date or statement period. The report must preserve source dates and flag absent ones."]
raw = {"workflow":"Company Research", "config":cfg, "assembled_at":utc_now(), "sources":sources,
       "validated_calculations":calculations, "limitations":limitations,
       "archive_definition":"All payloads returned by these nodes, before AI compaction; source-side truncation and omissions may remain."}
evidence = {"config":cfg,"assembled_at":raw["assembled_at"],"sources":compact,"validated_calculations":calculations,"limitations":limitations}
raw_file=save_runtime_json(raw,"raw_packet")
compact_file=save_runtime_json(evidence,"compact_packet")
archive=save_latest_evidence(raw)
returned_count=sum(s["status"] in ("returned","partial") for s in sources)
print(json.dumps({"record_kind":"packet","config":cfg,
 "raw_evidence_path":raw_file["raw_path"],"raw_evidence_sha256":raw_file["raw_sha256"],
 "compact_evidence_path":compact_file["raw_path"],"compact_evidence_sha256":compact_file["raw_sha256"],
 "has_evidence":returned_count>0,"source_count":len(sources),"returned_count":returned_count,"archive_receipt":archive,
 "response":"Evidence assembled: "+str(returned_count)+" of "+str(len(sources))+" sources returned data. Raw and compact packets are stored locally; no AI analysis has completed yet."},ensure_ascii=False))
'''
code("assemble", "Check arithmetic + assemble evidence", ASSEMBLE, 2410, 1260)
edge("all_sources", "assemble")

# Collection hands the pinned company package to the native automatic research node.
PACKAGE_BODY = PACKAGE_HELPER + '\n' + """
if not isinstance(_input,dict) or _input.get("record_kind")!="packet":
    raise ValueError("Missing validated evidence packet.")
raw=load_runtime_json(_input["raw_evidence_path"],_input.get("raw_evidence_sha256"))
compact=load_runtime_json(_input["compact_evidence_path"],_input.get("compact_evidence_sha256"))
if raw.get("config",{}).get("ticker")!=_input["config"]["ticker"]:
    raise ValueError("Evidence ticker differs from the workflow ticker.")
result=create_workbench_package(raw,WORKSPACE_ROOT/"outputs",compact)
print(json.dumps({"record_kind":"collection_result",**result},ensure_ascii=False))
"""
code("finalize", "Prepare company-specific research brief", PACKAGE_BODY, 2760, 1260)
edge("assemble", "finalize")
node("research", "agent.workbench_research", "Research company and save report", {"research_root":str(OUTPUTS / "company-research-runs"),"agent":"codex"}, 3130, 1260)
edge("finalize", "research")

now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
# UI Import/Export uses camelCase/React-Flow keys; MCP uses snake_case.
# Include both aliases so the identical artifact works through either supported entry point.
for n in NODES:
    n.update({"typeVersion":n["type_version"],"position":{"x":n["x"],"y":n["y"]},
              "continueOnFail":n["continue_on_fail"],"retryOnFail":n["retry_on_fail"],"maxTries":n["max_tries"]})
for e in EDGES:
    e.update({"source":e["source_node"],"target":e["target_node"],"sourceHandle":e["source_port"],"targetHandle":e["target_port"]})
workflow={"id":str(NS),"name":"Company Research — Automatic",
 "description":"Enter a ticker; choose Codex or Claude Code on the final research node, then Save and Execute. Nine collectors prepare a dated evidence package and company-specific brief; the Workbench Research node runs the selected agent in Analysis mode and saves the report. Prefers approved Exa, You.com/YDC and Bright Data research; discloses fallback search. Requires valuation, macroeconomics, microeconomics, event verification and price-reaction analysis. No manual folder, prompt or template. No trades. US 10-K/10-Q coverage; other issuer forms can be incomplete.",
 "status":"draft","static_data":{"execution_mode":"paper","artifact_version":8,"execution_verified":False,"source_concurrency_max":3,"user_input_node_id":NAMED["ticker"]["id"],"build_notes":"Requires the native research-agent-tools update: trusted codex/claude selection and the scoped public-research-v1 profile. Local Execute confirmation binds the selected agent to this execution; broad destructive-tool and external-agent settings remain off. The pinned dated evidence and dynamic brief feed the research node; each report has its own analysis folder. Earlier ENB and ANT reports establish the previous automatic Codex path only. This v8 agent/tool update is pending native build and live validation. Other agents can use the portable brief but need a tested adapter for automatic Fincept execution."},
 "nodes":NODES,"edges":EDGES,"created_at":now,"updated_at":now}
OUTPUTS.mkdir(parents=True,exist_ok=True)
target=OUTPUTS/"Company-Research.workflow.json"
target.write_text(json.dumps(workflow,ensure_ascii=False,indent=2)+"\n")
(HERE/"node-map.json").write_text(json.dumps({k:{"id":v["id"],"name":v["name"],"type":v["type"]} for k,v in NAMED.items()},indent=2)+"\n")
print(json.dumps({"path":str(target),"workflow_id":workflow["id"],"nodes":len(NODES),"edges":len(EDGES),"bytes":target.stat().st_size,"live_execution_verified":False}))
