"""Compatibility checks against the installed EdgarTools EntityFiling API; no network."""
from datetime import date, datetime
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import PropertyMock, patch

BASE = Path(__file__).resolve().parents[1] / "scripts/fincept_mcp/edgar/base.py"
SPEC = importlib.util.spec_from_file_location("fincept_edgar_metadata", BASE)
base = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(base)
from edgar.entity.filings import EntityFiling


class FixedClock(datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 11, 19, 12, 0, 0, tzinfo=tz)


def filing(filed, accession="0001628280-26-074338"):
    return EntityFiling(cik=2130357, company="Anthropic, PBC", form="S-1/A", filing_date=filed,
        report_date="", acceptance_datetime="", accession_no=accession, file_number="333-299633",
        items="", size=1000, primary_document="prospectus.htm", primary_doc_description="Amendment",
        is_xbrl=False, is_inline_xbrl=False)


class FilingMetadataTests(unittest.TestCase):
    def test_search_uses_entity_filing_date_with_inclusive_cutoff(self):
        newest = filing(date(2026, 11, 19))
        self.assertFalse(hasattr(newest, "filed"))
        company = SimpleNamespace(name="Anthropic, PBC", get_filings=lambda **kw: [
            newest, filing(date(2026, 10, 20), "boundary"), filing(date(2026, 10, 19), "old")])
        with patch.object(base, "Company", return_value=company), patch("datetime.datetime", FixedClock):
            result = base.search_filings("ANT", "S-1/A", months_back=1)
        self.assertTrue(result.get("success"), result)
        self.assertEqual(result["count"], 2)
        self.assertEqual([item["filed"] for item in result["filings"]], ["2026-11-19", "2026-10-20"])
        self.assertEqual(result["filings"][0]["accession_number"], newest.accession_no)
        self.assertEqual(set(result["filings"][0]), {"form", "filed", "accession_number", "description"})

    def test_documents_use_actual_date_field_and_keep_document_schema(self):
        latest = filing("2026-11-17")
        attachments = [SimpleNamespace(document="prospectus.htm", description="Prospectus", document_type="S-1/A"),
                       SimpleNamespace(document="exhibit.htm", description="Agreement", document_type="EX-10.1")]
        company = SimpleNamespace(name="Anthropic, PBC", get_filings=lambda **kw: [latest])
        with patch.object(base, "Company", return_value=company), patch.object(EntityFiling, "attachments", new_callable=PropertyMock, return_value=attachments):
            result = base.get_filing_documents("2130357", "S-1/A")
        self.assertTrue(result.get("success"), result)
        self.assertEqual(result["filed"], "2026-11-17")
        self.assertEqual(result["accession_number"], latest.accession_no)
        self.assertEqual(result["documents"], [
            {"filename": "prospectus.htm", "description": "Prospectus", "type": "S-1/A"},
            {"filename": "exhibit.htm", "description": "Agreement", "type": "EX-10.1"}])
        self.assertNotIn("filing_date", result)  # stable public output remains 'filed'

    def test_empty_search_returns_no_rows_and_empty_documents_are_explicit(self):
        for empty in ([], None):
            company = SimpleNamespace(name="Anthropic, PBC", get_filings=lambda **kw: empty)
            with self.subTest(empty=empty), patch.object(base, "Company", return_value=company):
                search = base.search_filings("ANT", "10-K")
                self.assertTrue(search.get("success"), search)
                self.assertEqual(search["count"], 0)
                self.assertEqual(search["filings"], [])
                documents = base.get_filing_documents("ANT", "10-K")
                self.assertIn("No 10-K filings found", documents["error"]["error"])
                self.assertNotIn("documents", documents)

    def test_provider_failure_is_not_disguised_as_empty_success(self):
        with patch.object(base, "Company", side_effect=RuntimeError("provider unavailable")):
            for operation in (base.search_filings, base.get_filing_documents):
                result = operation("ANT", "S-1/A")
                self.assertNotIn("success", result)
                self.assertEqual(result["error"]["error"], "provider unavailable")


if __name__ == "__main__":
    unittest.main()
