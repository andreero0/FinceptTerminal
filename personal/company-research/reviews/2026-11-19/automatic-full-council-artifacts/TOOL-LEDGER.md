# Tool ledger: ANT Full LLM Council (request 932f75fa-d565-4bac-b59c-ff517c1d71c8)

## Paid synthesis

| Task | Tier | New or reused | Status | Artifact |
|---|---|---|---|---|
| You.com Finance task `170f289f-3315-47a0-91d2-0a194beefaf4` (source run `9d49c751-8cf7-49ce-9d8a-8a9713c68619`, event 3179 / seq 467) | deep | Reused (bound evidence) | completed | shared/ydc.json |

No new You.com Finance or Research task was started by the chair or any seat. No exhaustive tier. Every member prompt forbade paid synthesis; all five seats reported none. shared/ydc.json matches the bound evidence object exactly (confirmed by root integration reviewer). The no-new-paid-call statement rests on chair records and seat self-reports, not a provider billing audit.

## Chair live calls (detail: chair/tool-calls.md)

| Tool | Purpose | Result |
|---|---|---|
| Fincept get_quote ANT | Close, range, volume | Success: 97.17, H 115.10, L 92.72, vol 851,818,130 |
| Fincept tool_list (x2), tool_describe ma_dcf | Find `valuation_cashflows` | Not found in external MCP catalogue; ma_dcf is single-growth and not used. Gap disclosed |
| Fincept get_equity_news ANT | News discovery | Degraded: 6 of 10 items insect stories (ticker collision) |
| Exa web_search_exa (x3) | First-day trading; index inclusion; D.C. Circuit en banc | Success |
| Bright Data scrape_as_markdown | Issuer pricing release (anthropic.com, 18 Nov 2026) | Success |
| You.com you-search (search only) | Fully diluted share reporting | Success; snippets used as leads |

Fincept MCP stayed available throughout. Seat permission note: the C wrapper (review-codex) runs Codex with approvals and sandbox bypassed, and the G wrapper (agy) skips permissions; T alone ran under a read-only sandbox. Read-only was a prompt rule for every seat, and git status after all phases showed no seat writes. No native public-research-v2 sandbox is claimed; seats ran in the owned public worktree with existing external permissions.

## Seat tool use (self-reported in answers)

| Seat | Tools | Failures and fallbacks |
|---|---|---|
| C | Local read-only Python; Exa; Bright Data; Fincept tool_list / tool_describe; web.run | Fincept `valuation_cashflows`: "Tool not found". Bright Data rejected FTSE Russell PDF (binary); fell back to web.run |
| T | Local extracts; Fincept catalogue; Bright Data (issuer release); Exa | `valuation_cashflows` not found; manual arithmetic |
| M | Local read-only extracts only | None used |
| X | Local extracts; Exa once (first-day reporting) | Cursor connection reconnect during unknowns phase (self-recovered) |
| G | Local evidence only (no live tools stated) | None reported |

## Evidence provider failures inside the package

- S10A (fed funds): error; rate not verified.
- S00 listing_status "unverified": stale, contradicted by S05 and S01.
- S01 market cap and shares outstanding, S02 EV: arithmetic failures; not used.
- S04, S06, S09: not applicable.
