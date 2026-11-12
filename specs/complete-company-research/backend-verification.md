# Backend verification

The relevant public Fincept catalogue includes SEC issuer metadata/filings/prospectuses and XBRL facts, company-name news, policy rates/yield curves, CPI/GDP, listed-peer fundamentals/prices/history, and explicit valuation arithmetic. For registration-stage ANT, absent trading history and absent 10-K/10-Q are inapplicable requests, not invented data to fill.

## Changes
- `sec_filing_content.py` retrieves real HTTPS SEC archive bodies with a 20 MiB decoded-response bound, 45-second stream-duration check and bounded text pages (default 100,000, maximum 2,000,000 characters). Rejects off-host/different-filing redirects and challenge/placeholder bodies. Preserves raw/text hashes, issuer/accession, URL, UTC retrieval timestamp, content size, coverage and next offset. Visible financial text preserves table row/cell separators.
- `sec_data.py filing_content URL [offset] [limit]` now delegates to actual retrieval instead of returning a successful stub. Connector catalogue advertises paging.
- Legacy `mcp.edgar.main get_filing_text CIK FORM` resolves exact form via SEC submissions and returns actual bounded text plus complete-document hash/truncation metadata. It no longer returns an attachment object representation. Exact ticker lookup avoids a guessed first company-name match.
- CPI YoY matches the same calendar month one year earlier. Missing/invalid bases produce null plus a reason; no positional row substitution.

## Validation
- Twelve focused unittest cases pass under Fincept venv-numpy2; compiled Python files and diff whitespace check pass. Tests cover actual text extraction, hidden code exclusion, paging/reassembly/hash consistency, URL/redirect boundaries, response/input bounds, block pages, HTTP403, connector CLI argument routing, exact CIK/form and missing-month CPI.
- Live standalone ANT S-1/A fetch on November11 retrieved14,798,483 raw bytes and1,643,382 text characters, complete at limit2,000,000. Accession0001628280-26-072484, filedNovember10. Raw SHA25651d346c73cb39da1ce4f17ae8a01f3b96e6c0ce93c182fb5efdba2fd6ee324e9; text SHA25645dd9c6087bdc850b7ba79618b1aab62bebcba473b2f990f8390274218d3cd88. Probe artifacts in build/research-backend-probes (copy required evidence before worktree cleanup).
- Live legacy command returned100,000 actual characters with explicit has_more=true, next_offset100000 and same full-document hashes.
- Live CPI now returns October2026 YoY null because October2025 is absent; September2026 comparison correctly uses September2025.

## Limitations / observed failures
- Existing deployed edgar_resolve_cik and legacy filing-text calls timed out120s; deployed get_equity_info(ANT) and get_equity_peers(MSFT,GOOGL,NVDA,ORCL) timed out90s. Source helper success does not yet establish installed MCP success; retest after approved installation.
- FRED Macro Dashboards requires a missing FRED_API_KEY; no key/account provisioned. Public keyless Fed and FRED-CSV connectors work. Yield curve requestedNovember10 returnedNovember9 observations; preserve observation dates and decimal rate units.
- Existing ma_dcf adapter silently assumes EBIT85%EBITDA (or15%revenue), tax21%, capex=depreciation and working-capital change0. Its output cannot validate ANT economics. Use the separately checked explicit-cash-flow calculator and sourced assumptions.
- SEC pages larger than20MiB fail clearly. Pages over2M extracted characters require paging and consistent complete-document hashes. This is text extraction, not an audit of financial facts; downstream calculations still require source/table reconciliation.


Final installed verification on November12 supersedes the initial deployment-status gaps above: PLTR/MSFT profiles and peer comparison returned successfully after the cold-thread service repair. SEC full filing content was exercised in the live research run; the date-filter and empty-result fixes subsequently passed live checks. The actual filing data list, rather than a generic metadata row count, determines availability. The focused Python suite now passes49 cases.
