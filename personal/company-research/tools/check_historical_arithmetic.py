"""Historical arithmetic and malformed-section regression checks; offline fixtures only."""
import json
from pathlib import Path
import runpy
import tempfile
ROOT=Path(__file__).resolve().parent
TEST_DIR=tempfile.TemporaryDirectory(prefix='arithmetic-fixtures-',dir=ROOT)
TEST_ROOT=Path(TEST_DIR.name)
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
print(json.dumps({"historical_arithmetic_checks":"passed"}))
TEST_DIR.cleanup()
