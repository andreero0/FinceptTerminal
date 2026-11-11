"""Offline deterministic routing and arithmetic checks. No network, services or model calls; all test writes stay in a disposable scratch directory."""
import collections
import contextlib
import io
import hashlib
import json
from pathlib import Path
import runpy
import tempfile
from runtime_helpers import WORKSPACE_ROOT

ROOT=Path(__file__).resolve().parent
PATH=WORKSPACE_ROOT/"outputs/Company-Research.workflow.json"
WF=json.loads(PATH.read_text())
MAP=json.loads((ROOT/"node-map.json").read_text())
TEST_DIR=tempfile.TemporaryDirectory(prefix="offline-routing-",dir=str(ROOT))
TEST_ROOT=Path(TEST_DIR.name)
NODES={n["id"]:n for n in WF["nodes"]}
assert len(NODES)==len(WF["nodes"])
assert len({e["id"] for e in WF["edges"]})==len(WF["edges"])
assert not any(n["type"].startswith(("trading.","mcp.")) for n in WF["nodes"])
assert all(not n["type"].startswith("agent.") or n["type"]=="agent.workbench_research" for n in WF["nodes"])
assert WF["static_data"]["artifact_version"]==8
assert NODES[MAP["research"]["id"]]["parameters"]["agent"]=="codex"
TICKER=NODES[MAP["ticker"]["id"]]["parameters"]["value"]
LIVE_PATH=PATH.parent/"Latest-Company-Evidence.json"
LIVE_BYTES=LIVE_PATH.read_bytes()
LIVE_SOURCES={s["source_id"]:s for s in json.loads(LIVE_BYTES)["sources"]}
IN=collections.defaultdict(list)
for e in WF["edges"]:
    assert e["source_node"] in NODES and e["target_node"] in NODES
    assert e["source"]==e["source_node"] and e["target"]==e["target_node"]
    assert e["sourceHandle"]==e["source_port"] and e["targetHandle"]==e["target_port"]
    IN[e["target_node"]].append(e)
for n in WF["nodes"]:
    assert n["position"]=={"x":n["x"],"y":n["y"]} and n["typeVersion"]==n["type_version"]

def simulate(mode):
    results={}
    pending=list(NODES)
    while pending:
        before=len(pending)
        for ident in pending[:]:
            n=NODES[ident]
            if any(e["source_node"] not in results for e in IN[ident]): continue
            pending.remove(ident)
            inputs=[]
            for e in IN[ident]:
                ok,val=results[e["source_node"]]
                if not ok:
                    if n["type"]=="control.error_handler": inputs.append({"_error":True,"error":val,"node_id":e["source_node"],"node_name":NODES[e["source_node"]]["name"]})
                    continue
                if isinstance(val,dict):
                    if val.get("_skipped"): continue
                    if "_branch" in val:
                        if e["source_port"] in ("output_true","output_success") and val["_branch"]!="true": continue
                        if e["source_port"] in ("output_false","output_error") and val["_branch"]!="false": continue
                    if isinstance(val.get("_ports"),dict) and e["source_port"] in val["_ports"]:
                        inputs.append(val["_ports"][e["source_port"]]); continue
                inputs.append(val)
            if IN[ident] and not inputs:
                results[ident]=(True,{"_skipped":True}); continue
            key=next(k for k,v in MAP.items() if v["id"]==ident)
            typ=n["type"]
            if key.startswith("S") and key.endswith("_fetch"):
                if mode=="recorded_evidence": results[ident]=(True,LIVE_SOURCES[key[:3]]["data"])
                elif mode=="all_sources_fail" or key!="S02_fetch": results[ident]=(False,"OFFLINE FIXTURE: source unavailable")
                else: results[ident]=(True,{"symbol":TICKER,"company_name":"OFFLINE TEST FIXTURE","description":"Placeholder fixture only","currency":"USD","current_price":20,"timestamp":1})
                continue
            if typ=="trigger.manual": val={"triggered":True}
            elif typ=="core.set": val={**inputs[0],n["parameters"]["key"]:n["parameters"]["value"]}
            elif typ=="control.merge": val=inputs
            elif typ=="control.error_handler":
                val=inputs[0].copy() if isinstance(inputs[0],dict) else {"value":inputs[0]}
                val["_branch"]="false" if any(isinstance(x,dict) and x.get("_error") for x in inputs) else "true"
            elif typ=="control.if_else": val={**inputs[0],"_branch":"true" if inputs[0]["has_evidence"] else "false"}
            elif typ=="agent.workbench_research":
                # This simulator checks collector routing only. Native authorization,
                # lifecycle and report persistence have separate C++/app checks.
                val={"native_research_not_invoked_offline":True,"handoff_status":inputs[0].get("handoff_status")}
            elif typ=="utility.code":
                out=io.StringIO()
                local_code=n["parameters"]["code"].replace(str(ROOT.parent.parent),str(TEST_ROOT))
                with contextlib.redirect_stdout(out): exec(compile(local_code,key,"exec"),{"_input":inputs[0]})
                val=json.loads(out.getvalue())
            else: raise AssertionError(typ)
            results[ident]=(True,val)
        assert len(pending)<before,"Cycle or unresolved dependency"
    package=results[MAP["finalize"]["id"]][1]
    assert package["status"]=="evidence_collected_only"
    assert package["ai_run_started"] is False and package["research_recommendation_completed"] is False
    packet=results[MAP["assemble"]["id"]][1]
    assert packet["source_count"]==9
    saved=Path(package["evidence_path"])
    assert saved.resolve().is_relative_to(TEST_ROOT.resolve())
    assert hashlib.sha256(saved.read_bytes()).hexdigest()==package["evidence_sha256"]
    evidence=json.loads(saved.read_text())
    assert evidence["config"]["ticker"]==TICKER
    assert len(evidence["sources"])==9
    prompt=Path(package["prompt_path"]).read_text()
    assert package["prompt_chars"]==len(prompt)<=20000
    assert package["evidence_sha256"] in prompt and str(saved) in prompt
    assert all(service in prompt for service in ("Exa", "You.com/YDC Finance", "Bright Data"))
    assert "No MCP tools" not in prompt and "No other MCP servers" in prompt
    assert "tools-used ledger" in prompt and "one paid synthesis task" in prompt
    assert "bounded, structured extracts" in prompt
    assert not list(TEST_ROOT.rglob("Latest-Company-Research.md"))
    if mode=="all_sources_fail": assert package["usable_source_count"]==0
    if mode=="partial_sources": assert package["usable_source_count"]==1
    if mode=="recorded_evidence":
        got={s["source_id"]:s for s in evidence["sources"]}
        if LIVE_SOURCES["S06"]["status"] in ("error", "unusable"):
            assert got["S06"]["status"]==LIVE_SOURCES["S06"]["status"]
        for sid,source in LIVE_SOURCES.items(): assert got[sid]["data"]==source["data"],sid
    return {"scenario":mode,"status":package["status"],"usable_source_count":package["usable_source_count"],"prompt_chars":len(prompt),"snapshot_hash_verified":True}

checks=[simulate(mode) for mode in ("all_sources_fail","partial_sources","recorded_evidence")]
assert LIVE_PATH.read_bytes()==LIVE_BYTES,"Offline checks changed live evidence"
helpers=runpy.run_path(str(ROOT/"runtime_helpers.py"))
# The last real run can change ticker/coverage. Exercise the Section-object
# regression with an explicit fixture rather than assuming the current S06 shape.
helpers["source_envelope"].__globals__["RUNTIME_ROOT"]=TEST_ROOT/"helper-fixtures"
helpers["source_envelope"].__globals__["WORKSPACE_ROOT"]=TEST_ROOT
bad_section=helpers["source_envelope"]({"sections":{"mda":{"text":"Section(title='Management discussion')"}}},
                                      "TEST", "Invalid quarterly prose", "fixture", {"MD&A":"mda"})
assert bad_section["status"]=="unusable" and bad_section["unusable_section_objects"]==["MD&A"]
metrics=[{"key":key,"value":value,"months":12,"unit":"USD","concept":"fixture"} for key,value in [("revenue",100),("operating_income",20),("net_income",10),("operating_cash_flow",30),("capex",15)]]
src=[{"source_id":"S04","data":{"success":True,"data":{"annual":{"period_end":"2025-12-31","filed":"2026-02-01","metrics":metrics}}}}]
calc=helpers["annual_calculations"](src)
assert calc["values"]["operating_margin_pct"]["value"]==20
assert calc["values"]["net_margin_pct"]["value"]==10
assert calc["values"]["raw_fcf"]["value"]==15
assert calc["values"]["raw_fcf_margin_pct"]["value"]==15
metrics[-1]["value"]=-15
assert "raw_fcf" not in helpers["annual_calculations"](src)["values"]
metrics[-1]["value"]=15
metrics[0]["months"]=3
assert "operating_margin_pct" not in helpers["annual_calculations"](src)["values"]
assert "raw_fcf_margin_pct" not in helpers["annual_calculations"](src)["values"]
metrics[0]["months"]=12
metrics.append({"key":"eps_diluted","value":2,"months":12,"unit":"USD/shares","concept":"us-gaap:EarningsPerShareDiluted"})
dated=src+[{"source_id":"S01","data":{"price":20,"currency":"USD","market_timestamp":"2026-05-01"}},
           {"source_id":"S02","data":{"market_cap":150,"currency":"USD","market_cap_as_of":"2026-05-01"}}]
ratios=helpers["annual_calculations"](dated)["historical_valuation_arithmetic"]["values"]
assert ratios["price_to_latest_fy_reported_diluted_eps"]["value"]==10
assert ratios["latest_fy_reported_earnings_yield_pct"]["value"]==10
assert ratios["market_cap_to_latest_fy_raw_fcf"]["value"]==10
assert ratios["latest_fy_raw_fcf_yield_pct"]["value"]==10
dated[1]["data"].pop("market_timestamp")
dated[1]["data"]["timestamp"]=1
assert not helpers["annual_calculations"](dated)["historical_valuation_arithmetic"]["values"]
print(json.dumps({"offline_checks":checks,"synthetic_arithmetic_checks":"passed","live_execution_verified":False},indent=2))
TEST_DIR.cleanup()
