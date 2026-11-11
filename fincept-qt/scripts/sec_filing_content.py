"""Bounded, provenance-preserving retrieval of public SEC filing documents.

CLI: sec_filing_content.py <https SEC archive URL> [offset=0] [limit=100000]
The output explicitly describes a text page; success never means an unreturned
part of the filing was read. All hashes refer to the complete downloaded document.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import time
from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

import requests

MAX_DOCUMENT_BYTES = 20 * 1024 * 1024
MAX_PAGE_CHARS = 2_000_000
DEFAULT_PAGE_CHARS = 100_000
HEADERS = {
    "User-Agent": "Fincept Terminal financial research contact@fincept.com",
    "Accept": "text/html, application/xhtml+xml, text/plain, application/xml",
}
_ARCHIVE_PATH = re.compile(r"/Archives/edgar/data/(?P<cik>[0-9]{1,10})/(?P<accession>[0-9]{18})/(?P<file>[A-Za-z0-9_.-]+)\Z")
_VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
_BLOCKS = {"p", "div", "tr", "table", "section", "article", "h1", "h2", "h3", "h4", "h5", "h6", "li", "br", "hr"}


def validate_filing_url(url: str):
    p = urlsplit(url)
    if (p.scheme != "https" or p.hostname not in {"www.sec.gov", "sec.gov"} or
            p.username or p.password or p.port not in {None, 443} or p.query or p.fragment):
        raise ValueError("Only HTTPS SEC archive document URLs are accepted")
    match = _ARCHIVE_PATH.fullmatch(p.path)
    if not match or not match["file"].lower().endswith((".htm", ".html", ".txt", ".xml")):
        raise ValueError("Expected an SEC archive URL containing CIK, accession and a text/HTML/XML document")
    return match.groupdict()


class FilingTextParser(HTMLParser):
    """Retain visible financial text with row/cell boundaries; omit code/hidden XBRL."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.stack = []
        self.hidden_depth = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        hidden = (tag in {"script", "style", "head", "ix:hidden"} or "hidden" in attrs or
                  bool(re.search(r"(?:display\s*:\s*none|visibility\s*:\s*hidden)", attrs.get("style", ""), re.I)))
        if tag not in _VOID:
            self.stack.append(tag)
            if hidden and self.hidden_depth is None:
                self.hidden_depth = len(self.stack)
        if self.hidden_depth is None:
            if tag in _BLOCKS:
                self.parts.append("\n")
            elif tag in {"td", "th"}:
                self.parts.append("\t")

    def handle_endtag(self, tag):
        if self.hidden_depth is None and tag in _BLOCKS:
            self.parts.append("\n")
        if tag in self.stack:
            last = len(self.stack) - 1 - self.stack[::-1].index(tag)
            del self.stack[last:]
        if self.hidden_depth is not None and len(self.stack) < self.hidden_depth:
            self.hidden_depth = None

    def handle_data(self, data):
        if self.hidden_depth is None:
            self.parts.append(re.sub(r"\s+", " ", data))

    def text(self):
        lines = [re.sub(r"[ ]+", " ", line).strip(" ") for line in "".join(self.parts).splitlines()]
        return "\n".join(line for line in lines if line.strip())


def _read_response(session, url):
    current = url
    started = time.monotonic()
    original_identity = validate_filing_url(url)
    for _ in range(4):
        validate_filing_url(current)
        response = session.get(current, headers=HEADERS, stream=True, timeout=(10, 30), allow_redirects=False)
        try:
            if response.status_code in {301, 302, 303, 307, 308}:
                location = response.headers.get("Location")
                if not location:
                    raise ValueError("SEC redirect did not include a destination")
                current = urljoin(current, location)
                redirected = validate_filing_url(current)  # reject off-host/private destinations before fetching
                if (redirected["cik"].lstrip("0"), redirected["accession"]) != (original_identity["cik"].lstrip("0"), original_identity["accession"]):
                    raise ValueError("SEC redirect changed issuer or filing accession")
                continue
            response.raise_for_status()
            length = response.headers.get("Content-Length", "")
            if length.isdigit() and int(length) > MAX_DOCUMENT_BYTES:
                raise ValueError("SEC document exceeds the 20 MiB retrieval limit")
            chunks = []; size = 0
            for chunk in response.iter_content(chunk_size=65536):
                if time.monotonic() - started > 45:
                    raise ValueError("SEC document retrieval exceeded the 45-second duration limit")
                size += len(chunk)
                if size > MAX_DOCUMENT_BYTES:
                    raise ValueError("SEC document exceeds the 20 MiB retrieval limit")
                chunks.append(chunk)
            content_type = response.headers.get("Content-Type", "")
            encoding = response.encoding if "charset=" in content_type.lower() else "utf-8"
            return b"".join(chunks), current, content_type, encoding
        finally:
            response.close()
    raise ValueError("Too many SEC document redirects")


def fetch_filing_content(filing_url: str, offset: int = 0, limit: int = DEFAULT_PAGE_CHARS, *, session=None):
    owned_session = session is None
    try:
        identity = validate_filing_url(filing_url)
        if isinstance(offset, bool) or isinstance(limit, bool) or not isinstance(offset, int) or not isinstance(limit, int):
            raise ValueError("offset and limit must be integers")
        if offset < 0 or not 1 <= limit <= MAX_PAGE_CHARS:
            raise ValueError(f"offset must be nonnegative; limit must be between 1 and {MAX_PAGE_CHARS}")
        if owned_session:
            session = requests.Session()
        raw, final_url, content_type, encoding = _read_response(session, filing_url)
        final_identity = validate_filing_url(final_url)
        if (identity["cik"].lstrip("0"), identity["accession"]) != (final_identity["cik"].lstrip("0"), final_identity["accession"]):
            raise ValueError("SEC redirect changed issuer or filing accession")
        document = raw.decode(encoding or "utf-8", errors="replace")
        is_html = "html" in content_type.lower() or bool(re.search(r"<(?:html|body|div|table)\b", document[:5000], re.I))
        if is_html:
            parser = FilingTextParser(); parser.feed(document); text = parser.text()
        elif "xml" in content_type.lower() or final_url.lower().endswith(".xml"):
            parser = FilingTextParser(); parser.feed(document); text = parser.text()
        else:
            text = document.strip()
        if len(text.strip()) < 300:
            raise ValueError("SEC response did not contain a meaningful filing body")
        prefix = text[:5000].lower()
        if any(x in prefix for x in ["your request originates from an undeclared automated tool", "request rate threshold exceeded", "access denied", "please enable javascript and cookies to continue"]):
            raise ValueError("SEC returned a block/challenge page instead of filing content")
        total = len(text)
        if offset > total:
            raise ValueError("offset is beyond the end of the filing text")
        page = text[offset:offset + limit]; end = offset + len(page)
        acc = identity["accession"]
        data = {
            "requested_url": filing_url, "url": final_url, "content_type": content_type,
            "cik": int(identity["cik"]), "accession_number": f"{acc[:10]}-{acc[10:12]}-{acc[12:]}",
            "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "raw_bytes": len(raw), "raw_sha256": hashlib.sha256(raw).hexdigest(),
            "text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            "total_characters": total, "offset": offset, "returned_characters": len(page),
            "text": page, "truncated": offset > 0 or end < total,
            "has_more": end < total, "next_offset": end if end < total else None,
            "extraction": "visible text; table rows newline-separated and cells tab-separated; no financial facts inferred",
        }
        return {"success": True, "data": data}
    except (ValueError, TypeError, requests.RequestException, LookupError) as exc:
        return {"success": False, "error": str(exc), "code": "filing_content_unavailable", "parameters": {"filing_url": filing_url, "offset": offset, "limit": limit}}
    finally:
        if owned_session and session is not None:
            session.close()


def latest_filing_url(ticker_or_cik: str, form: str, *, session=None):
    """Resolve only exact ticker/CIK and exact form from official SEC submissions."""
    owned = session is None
    if owned:
        session = requests.Session()
    try:
        ident = str(ticker_or_cik or "").strip().upper()
        if ident.isdigit() and 0 < int(ident) < 10**10:
            cik = int(ident)
        else:
            if not re.fullmatch(r"[A-Z0-9.-]{1,20}", ident):
                raise ValueError("Use an exact SEC ticker or CIK; company-name guesses are not accepted")
            r = session.get("https://www.sec.gov/files/company_tickers.json", headers=HEADERS, timeout=(10, 30)); r.raise_for_status()
            matches = [v for v in r.json().values() if str(v.get("ticker", "")).upper() == ident]
            if len(matches) != 1:
                raise ValueError("No unique exact SEC ticker match; supply the verified issuer CIK")
            cik = int(matches[0]["cik_str"])
        r = session.get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json", headers=HEADERS, timeout=(10, 30)); r.raise_for_status()
        data = r.json(); recent = data.get("filings", {}).get("recent", {})
        matches = [i for i, value in enumerate(recent.get("form", [])) if value == form]
        if not matches:
            raise ValueError(f"No {form} in the issuer's recent SEC submissions; not a downloaded filing")
        i = matches[0]; acc = recent["accessionNumber"][i]; document = recent["primaryDocument"][i]
        url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{document}"
        validate_filing_url(url)
        return {"url": url, "cik": cik, "company_name": data.get("name"), "form": form, "filed": recent["filingDate"][i], "accession_number": acc}
    finally:
        if owned:
            session.close()


if __name__ == "__main__":
    try:
        if len(sys.argv) not in {2, 3, 4}:
            raise ValueError("Usage: sec_filing_content.py <SEC archive URL> [offset=0] [limit=100000]")
        result = fetch_filing_content(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0, int(sys.argv[3]) if len(sys.argv) > 3 else DEFAULT_PAGE_CHARS)
    except (ValueError, TypeError) as exc:
        result = {"success": False, "error": str(exc)}
    print(json.dumps(result, ensure_ascii=False, allow_nan=False))
    sys.exit(0 if result.get("success") else 1)
