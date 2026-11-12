# Independent valuation review — ANT rerun

Reviewed 2026-11-11. This is a run-specific audit reference, not a source of hardcoded ANT values for the generic workflow. No new web, paid-service or app calls were used.

## Evidence examined

- Original SEC S-1/A amendment 2, filed 2026-11-10, CIK 2130357, accession 0001628280-26-072484: https://www.sec.gov/Archives/edgar/data/2130357/000162828026072484/anthropicpbc-sx1ax2.htm
- Complete Fincept retrieval: `fincept-qt/build/research-backend-probes/ant-s1a-content.json`, 1,643,382 visible-text characters, `truncated=false`, text SHA256 `45dd9c6087bdc850b7ba79618b1aab62bebcba473b2f990f8390274218d3cd88`. Targeted source checks covered the functional expense table, capitalization and dilution tables, and commitments; this does not claim every legal exhibit was reviewed.
- Independent earlier capture and reconciliations: `/Users/kentrologia/Documents/Codex/2026-11-09/i-need-your-help-with-this/work/company-research/ant-verification/{SEC-S1A2-20261110.txt,verified-inputs.json,valuation-arithmetic-checks.json,verification-notes.txt}`. The second capture uses a different text extractor, so text hashes need not match.
- Issuer announcement retained in that folder: https://www.anthropic.com/news/roadshow-launch. These saved sources establish the reviewed disclosure status, not an assurance that no later update exists.

## Acceptance checklist for the new report

1. **Identity, price and date.** Confirm issuer/CIK, proposed versus trading ticker, actual research cutoff and latest effective filing. An offering range or midpoint is not an exchange quote. Missing pre-trading price history or periodic forms is not an invented zero or proof of a malfunction.
2. **Comparable accounting periods.** Keep annual, quarterly, nine-month, TTM and company-defined run-rate revenue separate. Show the TTM bridge. Separate facts, unaudited statements, management measures, external forecasts and model assumptions. Preserve currency and units.
3. **Margins and operating economics.** Derive gross margin from the functional cost-of-revenue disclosure. A company-wide compute/infrastructure or other nature-of-expense total is not automatically cost of revenue. Reconcile gross profit to research, sales and administration costs; explain cash-interest income and fair-value movements separately from operating profitability.
4. **Cash-flow quality.** Label CFO less cash PPE as that specific measure, not normalized FCFF. Reconcile equipment/lease prepayments, finance-lease principal, noncash asset additions, working capital, stock compensation and other share obligations. Do not silently treat cash-interest income as operating FCFF while separately adding the cash balance. Include future operating/reinvestment commitments in dated forecasts without also subtracting the same undiscounted commitments as present debt.
5. **Share and claim reconciliation.** Show legal, accounting-economic and broader potential dilution bases separately. Address subsidiary-held/noneconomic shares; options and treasury-stock reductions; RSUs; conversion timing; primary versus secondary issuance; placement shares; and future financing/dilution. Claims already included in diluted shares are not also debt deductions. Do not add option exercise proceeds again when treasury-stock treatment already incorporates them. Recompute price-dependent shares/proceeds for an offering-price sensitivity, or clearly label the fixed-share/fixed-cash illustration.
6. **One coherent valuation method.** FCFF uses annual operating cash flows and terminal enterprise value discounted at WACC, plus eligible current cash less current claims. Equity exit wealth uses actual shareholder distributions and the entire terminal equity wealth discounted at cost of equity. Retained cash is not an interim distribution; current cash is not added again. State exact payment dates and amount units. Five valuation-date anniversaries are not fiscal 2031 year-end. Show interim burn and financing rather than hiding them in unsupported terminal cash.
7. **Traceable assumptions and uncertainty.** Justify discount rate, reinvestment, margin, terminal metric/multiple or growth, cash requirements and dilution. An equity-minus-cash proxy is not a reconciled EV. If essential inputs are unresolved, withhold an intrinsic-value target; sourced capitalization ratios and clearly labeled reverse-valuation sensitivities remain useful. Do not reuse mechanically corrected old targets as validated new fair values.
8. **Independent verification and plain language.** Each computed scenario must contain exact `valuation-inputs` JSON with calculator inputs/output, and the prose table must agree. The separate checker verifies arithmetic only; a human/source audit still checks accounting, assumptions, dilution, peers and source support. Explain what would change a buy-more/hold/wait conclusion; do not convert calculator success into an automatic investment instruction.

## ANT source checks that must reconcile

Amounts below are USD millions except actual shares and ratios. These are audit references for this report only.

| Check | Source-backed reconciliation |
| --- | --- |
| TTM revenue through 2026-09-30 | 4,585 FY2025 − 2,545 9M2025 + 33,242 9M2026 = 35,282 |
| 9M2026 gross margin | (33,242 − functional cost of revenue 4,812) / 33,242 = 85.5243367%; total compute/infrastructure 18,808 is not the denominator's matching cost of revenue |
| Cash generation definitions | CFO 6,569 − cash PPE 925 = 5,644; less lease/equipment prepayments 1,955 = 3,689; less finance-lease principal 88 = 3,601; none alone establishes normalized forecast FCFF |
| Accounting-economic shares | 7,427,991,791 A + 4,811,839,840 N = 12,239,831,631 |
| Broader potential dilution | 7,430,143,944 A + 7,804,580,273 N + 1,704,567,865 net options + 1,073,701,297 RSUs = 18,012,993,379; explicitly name this basis and its public-benefit/rollover assumptions |
| Offering assumption | $74 is a preliminary midpoint; broader assumed equity capitalization = 1,332,961.510046, or 37.780214× TTM revenue on that basis |
| Cash basis | September actual cash plus short-term investments 131,845; pro forma as adjusted 212,684 already includes the specified proceeds/settlements; do not add those proceeds again |
| Rollover conversion | 1,563,617,444 conversion shares are already in the broader table; remaining convertible-note fair value is not an additional deduction for the same claim |
| Commitments | Approximately 900,900 is a multiyear, mixed-category commitment amount, not immediate funded debt; cash timing, contingencies and variable commitments remain material |

The 81,000 run-rate measure is a company-defined snapshot at 2026-10-31, not TTM recognized revenue or a management revenue forecast. Source financial-statement share tables may use thousands, while offering tables use actual counts.

## Calculator and report-checker review

- Independently reviewed `fincept-qt/scripts/mcp/research_valuation.py` and `personal/company-research/tools/check_report_valuation.py`. Both correctly discount terminal cash together with terminal enterprise value in equity-exit mode, preserve interim negatives, separate current and terminal bridges, and scale monetary units to actual shares.
- 19 calculator tests and 9 report-checker tests passed (including the final growth-bound regression). Separate Decimal hand calculations, without importing the live calculator, matched FCFF ($29.3165289256 per share) and equity-exit ($27.4628099174) synthetic fixtures. These are test values, not ANT estimates.
- The identified growth-bound discrepancy was corrected in the shared checker during this review: both now require growth greater than −1 and strictly below WACC.
- Checker success is deliberately limited: it does not establish source accuracy, economic assumptions, full prose/table consistency or suitability. Its mathematical comparison is independent of the live calculator; the report's source citations and dilution bridges still need this audit.

## Pending run checks and assumptions

Reviewed the final generated collector brief at `fincept-qt/build/collector-live-probes/ANT-20261111T163348Z/final-review-outputs/company-research-runs/ANT-20261111T163725Z-848a5218/WORKBENCH-PROMPT.txt` (16,861 characters). All eight generic acceptance areas are covered, including the added functional-cost/FCFF and price-dependent dilution safeguards. No ANT financial figures were inserted into the generic instructions. S05 context correctly identifies the November 10 S-1/A; missing registration period metadata is explicitly null, not an invented fiscal date.

Locally recomputed hashes match the final manifest: prompt SHA256 `1eea3251e57ce9aff7242c5297334fef801b3a7ace49306babd6cada3e6d3f31`; evidence SHA256 `39df62c2504f78578607af5a7f9c5e0381e393ce0e54bba2a038fac9f483617c`. The collector retained full latest S-1/A plus original S-1 and meaningful source availability states, rather than passing empty quote/statement payloads.

The final native report b47f98cb-f761-413f-b902-e59c667881b7 completed on November12 after source/editorial corrections. Six complete valuation records exactly match the actual corrected toolcalls and pass the independent Decimal checker. Source/accounting and prose-table review passed the scoped final audit. The delivery copy corrects one local-read tool count and records the later SEC repair; all six numerical models remain unchanged. These are conditional pro-forma illustrations, not verified intrinsic fair value. Research remains datedNovember11, with a separate November12 operational note.

Assumed the saved November 10 prospectus remains the relevant audited baseline. A later amendment, effective offering/pricing notice, changed cash/claims/share structure, or different company identity would change the conclusions and require refreshed evidence. No implementation edits were made for this review.
