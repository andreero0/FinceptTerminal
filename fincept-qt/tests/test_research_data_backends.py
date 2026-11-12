"""Behavioral regressions for missing CPI months and real, bounded SEC content."""
from pathlib import Path
import importlib.util
import json
import io
from contextlib import redirect_stdout
import sys
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import sec_filing_content as sec
import wisesheets_macro_data as macro

URL = "https://www.sec.gov/Archives/edgar/data/2130357/000162828026072484/anthropicpbc-sx1ax2.htm"
BODY = ("<html><head><title>Prospectus</title></head><body><h1>Prospectus financial statements</h1>"
        "<div style='display:none'>hidden-billion-dollar-value</div><script>evil_script()</script>"
        "<table><tr><th>Year</th><th>Revenue</th></tr><tr><td>2026</td><td>12,345</td></tr></table>"
        + "<p>Public company business disclosure and risks for investors.</p>" * 20 + "</body></html>").encode()


class Response:
    def __init__(self, body=BODY, status=200, headers=None):
        self.body = body; self.status_code = status
        self.headers = headers or {"Content-Type": "text/html; charset=utf-8"}
        self.encoding = "utf-8"; self.closed = False
    def raise_for_status(self):
        if self.status_code >= 400: raise sec.requests.HTTPError(f"HTTP {self.status_code}")
    def iter_content(self, chunk_size):
        for i in range(0, len(self.body), chunk_size): yield self.body[i:i+chunk_size]
    def close(self): self.closed = True


class Session:
    def __init__(self, *responses): self.responses = list(responses); self.urls = []
    def get(self, url, **kwargs):
        self.urls.append(url); return self.responses.pop(0)


class BackendTests(unittest.TestCase):
    def test_real_visible_text_and_complete_metadata(self):
        response = Response(); result = sec.fetch_filing_content(URL, limit=2_000_000, session=Session(response))
        self.assertTrue(result["success"]); data=result["data"]
        self.assertIn("2026\t12,345", data["text"])
        self.assertNotIn("evil_script", data["text"]); self.assertNotIn("hidden-billion", data["text"])
        self.assertEqual(data["accession_number"], "0001628280-26-072484")
        self.assertEqual(data["raw_bytes"], len(BODY)); self.assertEqual(data["total_characters"], len(data["text"]))
        self.assertFalse(data["truncated"]); self.assertFalse(data["has_more"]); self.assertTrue(response.closed)
        self.assertEqual(len(data["raw_sha256"]), 64); self.assertEqual(len(data["text_sha256"]), 64)

    def test_pagination_exposes_missing_body_and_hash_matches(self):
        first = sec.fetch_filing_content(URL, limit=100, session=Session(Response()))["data"]
        second = sec.fetch_filing_content(URL, offset=first["next_offset"], limit=2_000_000, session=Session(Response()))["data"]
        full = sec.fetch_filing_content(URL, limit=2_000_000, session=Session(Response()))["data"]
        self.assertTrue(first["truncated"]); self.assertTrue(first["has_more"])
        self.assertTrue(second["truncated"]); self.assertFalse(second["has_more"])
        self.assertEqual(first["text"]+second["text"], full["text"])
        self.assertEqual(first["text_sha256"], second["text_sha256"])

    def test_external_private_and_malformed_urls_are_rejected_without_network(self):
        for url in ["http://www.sec.gov/Archives/edgar/data/1/000000000126000001/a.htm", "https://localhost/data/a.htm",
                    URL+"?redirect=http://localhost", URL.replace("www.sec.gov", "www.sec.gov.evil.test"), URL.replace("/2130357/", "/../")]:
            with self.subTest(url=url):
                session=Session(); result=sec.fetch_filing_content(url, session=session)
                self.assertFalse(result["success"]); self.assertEqual(session.urls, [])

    def test_redirect_external_or_different_filing_is_not_followed(self):
        for target in ["https://example.com/filing.html", URL.replace("2130357", "9999999")]:
            session=Session(Response(status=302,headers={"Location":target}))
            result=sec.fetch_filing_content(URL, session=session)
            self.assertFalse(result["success"]); self.assertEqual(len(session.urls),1)

    def test_block_page_and_placeholder_are_failures(self):
        for body in [b"Filing content download would be implemented here", b"<html><body>Access denied"+b" blocked"*100+b"</body></html>"]:
            self.assertFalse(sec.fetch_filing_content(URL, session=Session(Response(body)))["success"])

    def test_body_size_and_input_limits_fail_loudly(self):
        with patch.object(sec, "MAX_DOCUMENT_BYTES", 100):
            self.assertFalse(sec.fetch_filing_content(URL, session=Session(Response()))["success"])
        for offset,limit in [(-1,10),(0,0),(0,2_000_001),(True,10)]:
            self.assertFalse(sec.fetch_filing_content(URL,offset,limit,session=Session())["success"])

    def test_cpi_uses_calendar_month_not_row_position(self):
        rows=[{"date":f"2025-{m:02d}-01","value":100.0} for m in range(1,13) if m!=10]
        rows += [{"date":f"2026-{m:02d}-01","value":110.0} for m in range(1,11)]
        with patch.object(macro,"_fred",return_value=rows): result=macro.get_inflation_historical(2026,2026)
        data={r["date"]:r for r in result["data"]}
        self.assertEqual(data["2026-09-01"]["yoy_pct"],10.0)
        self.assertIsNone(data["2026-10-01"]["yoy_pct"])
        self.assertEqual(data["2026-10-01"]["prior_year_month"],"2025-10")
        self.assertEqual(data["2026-10-01"]["yoy_status"],"unavailable_missing_prior_year_month")

    def test_cpi_invalid_base_not_infinite_or_fake_zero(self):
        with patch.object(macro,"_fred",return_value=[{"date":"2025-01-01","value":0},{"date":"2026-01-01","value":110}]):
            result=macro.get_inflation_historical()
        self.assertIsNone(result["data"][-1]["yoy_pct"])
        json.dumps(result,allow_nan=False)

    def test_sec_wrapper_delegates_actual_content(self):
        import sec_data
        wrapper=sec_data.SECDataWrapper(); wrapper.session=Session(Response())
        data=wrapper.get_filing_content(URL,0,2_000_000)
        self.assertTrue(data["success"]); self.assertIn("12,345",data["data"]["text"])

    def test_connector_cli_preserves_paging_arguments(self):
        import sec_data
        output=io.StringIO()
        with patch.object(sys,"argv",["sec_data.py","filing_content",URL,"100","200"]), \
             patch.object(sec_data.SECDataWrapper,"get_filing_content",return_value={"success":True,"data":{"text":"body"}}) as fetch, \
             redirect_stdout(output):
            sec_data.main()
        fetch.assert_called_once_with(URL,100,200)
        self.assertTrue(json.loads(output.getvalue())["success"])

    def test_company_filings_date_filters_are_inclusive_and_format_independent(self):
        import sec_data
        recent={
            "accessionNumber":["0000000001-26-000001","0000000001-26-000002","0000000001-26-000003"],
            "filingDate":["2026-11-09","2026-11-10","2026-11-12"],
            "form":["S-1","S-1/A","S-1/A"],
            "primaryDocument":["first.htm","amendment.htm","later.htm"]}
        cases=[("2026-11-10","",["2026-11-12","2026-11-10"]),
               ("","2026-11-10",["2026-11-10","2026-11-09"]),
               ("2026-11-10","2026-11-10",["2026-11-10"]),
               ("20261110","20261110",["2026-11-10"])]
        for start,end,expected in cases:
            with self.subTest(start=start,end=end):
                wrapper=sec_data.SECDataWrapper()
                with patch.object(wrapper,"_make_request",return_value={"filings":{"recent":recent}}) as fetch:
                    result=wrapper.get_company_filings(cik="1",start_date=start,end_date=end,limit=10)
                self.assertTrue(result["success"],result)
                self.assertEqual([row["filingDate"] for row in result["data"]],expected)
                fetch.assert_called_once_with("https://data.sec.gov/submissions/CIK0000000001.json")
                json.dumps(result,allow_nan=False)

    def test_company_filings_empty_results_never_fabricate_column_rows(self):
        import sec_data
        one={"accessionNumber":["0000000001-26-000001"],"filingDate":["2026-11-10"],
             "form":["S-1/A"],"primaryDocument":["amendment.htm"]}
        cases=[(one,{"start_date":"2026-11-12"}), (one,{"form_type":"10-K"}),
               ({key:[] for key in one},{})]
        for recent,filters in cases:
            with self.subTest(filters=filters,empty_source=not recent["filingDate"]):
                wrapper=sec_data.SECDataWrapper()
                with patch.object(wrapper,"_make_request",return_value={"filings":{"recent":recent}}):
                    result=wrapper.get_company_filings(cik="1",**filters)
                self.assertTrue(result["success"],result)
                self.assertEqual(result["data"],[])
                json.dumps(result,allow_nan=False)

    def test_company_filings_invalid_date_is_an_explicit_error(self):
        import sec_data
        recent={"accessionNumber":["0000000001-26-000001"],"filingDate":["2026-11-10"],
                "form":["S-1/A"],"primaryDocument":["amendment.htm"]}
        for filters in [{"start_date":"2026-02-30"},{"end_date":"not-a-date"}]:
            with self.subTest(filters=filters):
                wrapper=sec_data.SECDataWrapper()
                with patch.object(wrapper,"_make_request",return_value={"filings":{"recent":recent}}):
                    result=wrapper.get_company_filings(cik="1",**filters)
                self.assertIn("error",result)
                self.assertEqual(result["error"]["endpoint"],"company_filings")
                self.assertNotIn("data",result)

    def test_company_filings_preserves_records_urls_sorting_and_limit(self):
        import sec_data
        recent={"accessionNumber":["0000000001-26-000001","0000000001-26-000002"],
                "filingDate":["2026-11-09","2026-11-10"],"form":["S-1","S-1/A"],
                "primaryDocument":["first.htm","amendment.htm"]}
        wrapper=sec_data.SECDataWrapper()
        with patch.object(wrapper,"_make_request",return_value={"filings":{"recent":recent}}):
            result=wrapper.get_company_filings(cik="1",start_date="",end_date="",limit=1)
        self.assertTrue(result["success"],result)
        self.assertEqual(len(result["data"]),1)
        row=result["data"][0]
        self.assertEqual(row["accessionNumber"],"0000000001-26-000002")
        self.assertEqual(row["filing_url"],"https://www.sec.gov/Archives/edgar/data/1/000000000126000002/amendment.htm")
        self.assertEqual(row["complete_submission_url"],"https://www.sec.gov/Archives/edgar/data/1/0000000001-26-000002.txt")
        self.assertEqual(row["filing_detail_url"],"https://www.sec.gov/Archives/edgar/data/1/0000000001-26-000002-index.htm")
        self.assertEqual(result["parameters"],{"symbol":None,"cik":"1","form_type":None,
                                               "start_date":"","end_date":"","limit":1})

    def test_http_error_is_failure(self):
        result=sec.fetch_filing_content(URL,session=Session(Response(status=403)))
        self.assertFalse(result["success"])
        self.assertIn("403",result["error"])

    def test_exact_cik_latest_form_selection(self):
        class JsonResponse:
            def raise_for_status(self): pass
            def json(self):
                return {"name":"Verified Issuer","filings":{"recent":{
                    "form":["S-1/A","S-1"],"accessionNumber":["0001628280-26-072484","0001628280-26-067168"],
                    "primaryDocument":["anthropicpbc-sx1ax2.htm","anthropicpbc-sx1.htm"],"filingDate":["2026-11-10","2026-10-26"]}}}
        session=Session(JsonResponse())
        result=sec.latest_filing_url("2130357","S-1/A",session=session)
        self.assertEqual(result["url"],URL)
        self.assertEqual(session.urls,["https://data.sec.gov/submissions/CIK0002130357.json"])
        with self.assertRaises(ValueError): sec.latest_filing_url("ambiguous company name","S-1",session=Session())



if __name__ == "__main__": unittest.main()
