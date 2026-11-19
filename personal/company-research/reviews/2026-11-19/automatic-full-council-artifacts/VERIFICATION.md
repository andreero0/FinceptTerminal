# Chair verification: ANT Full LLM Council

request_id `932f75fa-d565-4bac-b59c-ff517c1d71c8`; ticker ANT; exported evidence SHA-256 `ea46ee132023c423cd11467e1a4e10491bf5a4d504a13a5976571871e9f70138`; original evidence SHA-256 `c019fb25e9c423f7d3f2675a1983411cb7f23c4036e85d5019cb0599a5e4b3cd`.

Chair: Claude Opus 5.5. Method: checked in mean-rank order (rank orders checking, not voting). Primary check source is S05 (424B4, accession 0001628280-26-074944) text inside Company-Evidence.json, searched with read-only extracts; arithmetic recomputed in Python (`python3 -I`).

## Peer ranks (1 = best; labels mapped through review-prompts/KEY.json)

| Answer | by C | by T | by M | by X | by G | Mean |
|---|---|---|---|---|---|---|
| C | (self) | 1 | 1 | 1 | 1 | 1.00 |
| T | 1 | (self) | 3 | 2 | 2 | 2.00 |
| X | 2 | 2 | 2 | (self) | 4 | 2.50 |
| M | 3 | 3 | (self) | 3 | 3 | 3.00 |
| G | 4 | 4 | 4 | 4 | (self) | 4.00 |

Label mapping: reviewer C ranked A(=T) 1, C(=X) 2, B(=M) 3, D(=G) 4. Reviewer T ranked D(=C) 1, B(=X) 2, A(=M) 3, C(=G) 4. Reviewer M ranked C(=C) 1, A(=X) 2, D(=T) 3, B(=G) 4. Reviewer X ranked B(=C) 1, C(=T) 2, D(=M) 3, A(=G) 4. Reviewer G ranked A(=C) 1, B(=T) 2, C(=M) 3, D(=X) 4.

## Verdict check

Top answer C: L2 / S2. Every load-bearing claim below was checked against S05 and held. T (second) reached the same verdict. All five seats reached L2 / S2 independently, so no verdict dispute exists.

## Material claims checked (held)

| # | Claim | Source checked | Result |
|---|---|---|---|
| 1 | Fully diluted economic shares 18,137,587,875 at $83 (7,585,256,149 A + 7,766,496,616 N + 1,712,133,811 net options + 1,073,701,297 RSUs + 2 control shares); treasury-stock netting 62,208,882 | S05 The Offering, "Additional Adjustments" table | Held. Gross potential 18,199,796,757 |
| 2 | Legal 13,219,642,276; accounting 12,372,801,316; difference 846,840,960 Public Benefit Fund shares | S05 The Offering / Capitalization | Held |
| 3 | Pro forma as adjusted cash and short-term investments $232,351m; RSU tax withholding $4.3bn; net proceeds about $104.8bn including placement ($117.0bn with option) | S05 Capitalization, Liquidity | Held |
| 4 | Finance-lease liability $1,674m; $1,950m is undiscounted | S05 Note 7 | Held |
| 5 | Functional cost of revenue 752 / 2,773 / 1,796 / 4,812; R&D 19,240; S&M 6,619; G&A 3,831 (9M26) | S05 Note 8 supplemental table | Held |
| 6 | Adjusted operating income (2,788) / (4,854) / (3,133) / 4,081; SBC 3,255 and non-cash charitable contributions 2,086 in 9M26 | S05 Non-GAAP reconciliation | Held |
| 7 | Consumption 26,306 / subscription 6,936 (9M26) | S05 Note 2 | Held |
| 8 | Cash flow: CFO 6,569; PP&E (925); prepayments (1,955); finance-lease principal (88); receivables (7,076) | S05 cash-flow statement | Held; subtotal 3,601 is descriptive |
| 9 | Commitments table total $319,993m; Google ≥ $121.3bn (Apr 2026 to Jul 2033) and Amazon ≥ $110.0bn (May 2026 to Apr 2036) "regardless of actual usage"; extra Google TPU compute $125-150bn excluded | S05 Contractual Obligations | Held |
| 10 | RPO $13.8bn, about 75% within 12 months | S05 Note 2 | Held |
| 11 | No customer above 10% of 9M26 revenue; top five about 25%; Customer A 12% in 2025 | S05 risk factors; Significant Customers | Held |
| 12 | Export restrictions on Fable 5 / Mythos 5 lifted; models redeployed | S05 risk factors ("We redeployed the Fable 5 and Mythos 5 models") | Held |
| 13 | Price cuts: Fable 5.1 about 25%, Opus 5.5 about 40% cost per task, "while preserving our margins" | S05 Business | Held |
| 14 | Amazon 14.6% / Google 13.4% of capital stock; uncapped Amazon 23.6% | S05 cover summary | Held |
| 15 | $14.8bn revolver availability; NPA capacity $77.0bn and equity commitments $5.0bn, reduced by $10.0bn and $2.5bn at placement closing | S05 MD&A Liquidity | Held |
| 16 | Seat C DCF: bear $14.34 / base $44.73 / bull $112.04 | Chair Python recomputation | Forward cases reproduced exactly (also confirmed by the root integration reviewer). Reverse: the earlier $245.013bn was correct arithmetic for a terminal-equivalent run rate but inconsistent forecast timing, since year 5 stayed $83.6bn; consistent solve F = (1,532.634 - PV[-12, 0, 23, 54]) x 1.13^5 / (1 + 1.035/0.095) = $231.443bn, revenue $1,052.0bn at 22% (see Corrections) |
| 17 | Seat T exit-multiple check: $23.07 / $67.55 / $151.81; reverse $123.3bn cash flow, about $616bn revenue at 20% | Chair Python recomputation | Reproduced exactly |
| 18 | Close $97.17, high about 115.10, low 92.72, volume 851,818,130 | Fincept get_quote live; Exa news | Held |
| 19 | D.C. Circuit en banc petition pending; government opposed 18 Nov | Exa: CourtListener 26-1049, Law360 18 Nov 2026 | Held at cutoff |

## Disagreements and how they were settled

1. **Fully diluted count** (C and T used the S05 table; G, M and X used gross sums). S05 table settles it at 18,137,587,875 at $83. M's printed equation used 0.047 and 0.553 for 47.041m and 553.441m (sums to 17,568.9m, not its 18,168.8m). G's own gross row omits the 1,590,190 holdback and its netting (53.1m) is recomputed at $97.17, not S05's $83 basis.
2. **Export restrictions** (C and T correct; G described continuing restrictions and an international-only shutdown; M and X used wording that read as still in force). S05 says the models were disabled for all customers, then redeployed after Commerce lifted the restrictions.
3. **Scenario method.** X and M: undiscounted multiples on legal shares, no cash bridge; rejected. G: arithmetic slips (81 × 1.32^5 = 324.605, not 324.546; × 1.46^5 = 537.340, not 534.570); bear case deducts burn twice; $175bn bear cash is an assumption labelled as fact. C and T kept.
4. **Nominating-committee exemption.** G overstated it as a full election; S05 says reliance only for that committee.

## Corrections (including chair's own)

- **Chair error:** "2026 Equity Facility" in QUESTION.md was an extraction artifact. Correct name: 2026 Equity Incentive Plan (flagged by T; repeated by M).
- **Chair error:** "about 18.17bn vs 18.14bn, unreconciled" in QUESTION.md. Superseded by S05's own table (C, T, G).
- **Chair wording:** export restriction noted without "lifted"; corrected in REPORT.
- **Root integration reviewer corrections (msg_a2c48c602728, accepted after chair check against S05 and recomputation):** (1) REPORT called 315m the day-one float; S05 says up to 315m existing-holder shares become eligible in addition to the 980m IPO shares. Fixed. (2) Reverse valuation kept the $83.6bn base 2031 cash flow and solved a separate $245.0bn terminal base; re-solved with one consistent 2031 cash flow: $231.4bn. Fixed. (3) L1 condition allowed price alone; now needs validated fundamentals and a refreshed valuation together, consistent with Watch W7. Fixed. (4) Gross shares 18,199,796,757 (S05, includes 2 non-economic Class T and Class F shares) vs 18,199,796,755 in calculator blocks (economic basis); basis labelled, not material. Follow-up msg_35a571d57fde confirmed these from S05 p318 and independent arithmetic. The reviewer is not a council seat; seat artifacts unchanged.
- **Chair draft (caught before publishing):** two unsourced claims (share of Q3 revenue from recent models; share outside top five) removed from REPORT after S05 search found no support.
- **G:** export restrictions described as continuing (wrong); consumption/subscription 26,328 / 6,914 (should be 26,306 / 6,936); adjusted operating loss 2025 / 9M25 (5,402) / (3,140) (should be (4,854) / (3,133)); SBC 2025 $1,158m (reconciliation shows $1,165m); $1.95bn used as lease liability; "liquid assets $131.845bn" excludes restricted cash; 55% API share, 60-80% token price declines, CRM 22x / NOW 28x peer multiples and "100% of compute from hyperscalers" unsupported by S05 or S11; FTC allegation detail unsupported; lock-up figures falsely precise (1.769bn / 479m vs S05's 1.7bn / 480m); Dec 14 "quiet period" inferred from Dec 13 dealer delivery.
- **M:** proceeds double-counted ($104.8bn + $26bn); EV adds $6.2bn note principal after counting conversion shares; 9M26 called "audited"; 2024 investing left blank (actual (22)).
- **X:** Rule 174 delivery read as FINRA quiet period; 28% holder figure attributed to four companies (S05: Amazon 14.6% + Google 13.4%); $81.34bn cover total includes secondary.
- **S01 / S02 provider fields:** market cap $1.272tn and EV $343.2bn wrong; not used.
- **YDC synthesis:** Amazon conversion $579.3m / 276.8m stale; S05 says $612.7m / 292,768,653.

## Unresolved unknowns

1. Offering closing and option exercise (expected 20 Nov 2026).
2. Normalised free cash flow after training compute and prepayments.
3. Exhibit-level true-up terms of Google, Amazon, Microsoft contracts (exhibits not in package).
4. En banc outcome and federal revenue at risk.
5. Fed funds rate (S10A errored).
6. Nasdaq-100 and Russell inclusion dates (inferred).
7. Investor return hurdle and governance tolerance (not supplied).
8. Peer multiples: no seat verified any against original filings.
