> Independently reviewed copy, 19 November 2026. The original Council report remains preserved in Fincept. This copy corrects one calendar detail: the 30-day overallotment option runs from the prospectus date (18 November), not the expected closing date (20 November). Source: S05, Underwriting, printed page 329. This editorial correction does not change the Council verdict. The financial scenarios remain assumptions, not established fair-value targets.

# ANT (Anthropic, PBC): Full LLM Council equity research report

Full council: five seats from four labs sat (OpenAI x2, Cursor, xAI, Google). Chair: Claude Opus 5.5 (Claude Code). Authorship: Full LLM Council with a Claude Code chair; not a Codex or Claude single-model report and not a two-agent review.

| Binding field | Value |
|---|---|
| request_id | `932f75fa-d565-4bac-b59c-ff517c1d71c8` |
| ticker | `ANT` (Anthropic, PBC Class A common stock, Nasdaq Global Select, USD, CIK 2130357) |
| Package ID | `ANT-20261119T225042Z-6c355605` |
| Original evidence SHA-256 (provenance, not recomputed) | `c019fb25e9c423f7d3f2675a1983411cb7f23c4036e85d5019cb0599a5e4b3cd` |
| Exported evidence SHA-256 (Company-Evidence.json, recomputed by chair and three seats) | `ea46ee132023c423cd11467e1a4e10491bf5a4d504a13a5976571871e9f70138` |
| Brief SHA-256 (RESEARCH-BRIEF.txt) | `8e60dff77d8e4c37bcb36486c01611bcf7c001a305c0e90a3bf1c5eb71fe7fd2` |
| Research cutoff | 19 Nov 2026, about 18:45 ET (23:45 UTC). Evidence assembled 22:50 UTC; S01 close timestamp 21:00:01 UTC |
| Valuation date | 19 Nov 2026, regular-session close $97.17 |

Research only. No trades, account actions or position sizes. Portfolio inputs were not supplied, so allocation is unassessed.

**Conflict disclosure.** The issuer is Anthropic, and the chair is a Claude model made by Anthropic. No Anthropic seat (A or S) was seated for that reason; the verdict below is the best-ranked non-Anthropic seat's verdict after chair fact-checking, and all five seats reached it independently.

## Decision brief

| Portfolio | Council verdict | Confidence | Seats agreeing |
|---|---|---|---|
| Long-term | **L2: watchlist; wait for defined evidence or price** | Medium | 5 of 5 |
| Short-term | **S2: no assessable setup yet** | High (4 seats), medium (1) | 5 of 5 |

- **Business.** Anthropic sells access to its Claude models, mostly metered by usage (79% of 9M 2026 revenue) plus subscriptions (21%), through its own platform, apps such as Claude Code and Claude.ai, and cloud marketplaces (44% of revenue).
- **Central question.** Can a company with $33.2bn of nine-month revenue, an 85.5% serving gross margin but training compute in R&D, and about $900.9bn of compute commitments turn revenue into enough durable cash per share to justify a roughly $1.76tn fully diluted value at $97.17?
- **Strongest supporting evidence.** Revenue rose from $2.545bn (9M 2025) to $33.242bn (9M 2026); operating cash flow turned positive at $6.569bn; management's run-rate metric was about $81bn at 31 Oct 2026; no customer above 10% of 9M 2026 revenue; about $232bn pro forma cash.
- **Strongest contrary evidence.** At $97.17 the diluted enterprise value is about $1.53tn, 43x trailing revenue; the reverse valuation needs about $231bn of annual cash flow by 2031 under the base path; $900.9bn of commitments, including Google ($121.3bn) and Amazon ($110bn) minimums payable regardless of usage; frontier training compute ($19.24bn of R&D in 9M 2026) must recur to stay competitive; public Class A holders have no control.
- **Valuation dependence.** Every intrinsic figure rests on assumed future cash margins after training compute. The base-case sensitivity is $44.73 per share; the price sits between base and bull.
- **Unresolved gaps.** Offering closing and option exercise (expected 20 Nov); normalised free cash flow; exhibit-level contract terms; D.C. Circuit en banc ruling; no deterministic `valuation_cashflows` calculator was available.

## Council process

1. Probes (17:52 ET): C, T, M, X (Cursor route), G all answered "ready" first try.
2. Unknowns pass: all five succeeded first try. Chair merged the lists and resolved 17 items from S05 and live tools (QUESTION.md, "Unknowns resolved").
3. Independent answers: all five succeeded first try; all five chose L2 and S2.
4. Anonymous peer review: each seat ranked the four other answers, relabelled A-D in a rotated order (review-prompts/KEY.txt); all five succeeded first try.
5. Chair verification: ranks set the checking order, not a vote. Mean ranks: C 1.00, T 2.00, X 2.50, M 3.00, G 4.00 (G last on all four ballots; C first on all four). Every claim seat C's verdict rests on was checked against S05 and held (VERIFICATION.md), so seat C's verdict is the council's. It is also unanimous.

No retries, substitutions or failures. No Warp seats. No Anthropic API seats.

## 1. Identity and listing

Anthropic, PBC, a Delaware public benefit corporation, CIK 2130357. Security: Class A common stock, symbol ANT, Nasdaq Global Select Market, USD (S05 cover, accession 0001628280-26-074944, filed 19 Nov 2026). Priced 18 Nov at $83.00; 980,000,000 shares (956,351,354 by the company, 23,648,646 by selling holders); 30-day option for 147,000,000 more (issuer release W01, scraped via Bright Data). First trade 11:48 ET at $111.50 through the IPO cross; closing of the offering expected 20 Nov and not confirmed at the cutoff. S00's `listing_status: unverified` is extractor lag, contradicted by S05 and S01.

Provider fields are wrong for this issuer and were not used: S01 `sharesOutstanding` 7,427,991,791 x $97.17 = $721.8bn, not its $1.272tn market cap; S02 EV $343.2bn fails basic arithmetic; S02 `total_revenue` $35.282bn is a trailing-twelve-month figure (9M 2026 $33,242m + Q4 2025 $2,040m), not an annual one.

## 2. Business, competition and macro

| Revenue, US$bn (S05 Note 2) | 2024 | 2025 | 9M 2026 |
|---|---:|---:|---:|
| Consumption | 0.288 | 3.796 | 26.306 |
| Subscription | 0.098 | 0.789 | 6.936 |
| Total | 0.386 | 4.585 | 33.242 |

- **Customers.** No customer over 10% of 9M 2026 revenue; top five about 25% (in 2025 Customer A was 12%). Customers with $100k+ trailing revenue rose from about 1,500 (Dec 2025) to over 11,900 (Sep 2026) and made up 74% of TTM revenue; about 40 million smaller customers made up the other 26%. US $23.47bn, international $9.77bn in 9M 2026.
- **Channel concentration.** Cloud marketplaces were 44% of 9M 2026 revenue and 52% of receivables. The same companies supply compute and are large shareholders.
- **Contracted revenue.** Remaining performance obligations $13.8bn at 30 Sep, about 75% within 12 months: small next to run-rate revenue, so most revenue is usage that can fall.
- **Pricing.** Management cut customer cost per task about 25% (Fable 5.1) and 40% (Opus 5.5) in Sep 2026 through lower prices and efficiency "while preserving our margins" (S05 Business). That shows customer value, not proven power to raise prices.
- **Competition.** OpenAI, Google and open-weight models. The 55% enterprise API share figure exists only in the untrusted YDC synthesis and is not used as a fact.
- **Macro channels.** Treasury curve 18 Nov 2026 (S10B): 2y 4.80%, 10y 5.07%, 30y 5.41%: high rates weigh on a value that sits mostly in distant years. CPI 3.72% y/y in Sep 2026 (S10C); fed funds not verified (S10A error). Power, chips and data-centre delivery set capacity and cost. Export controls: Commerce restricted Fable 5 and Mythos 5 in June 2026; the restrictions were later lifted and the models redeployed (S05, search "We redeployed"). Recurrence is the risk.

## 3. Financials (US$m; 2024 and 2025 audited, nine-month periods unaudited; S05)

| Item | 2024 | 2025 | 9M 2025 | 9M 2026 |
|---|---:|---:|---:|---:|
| Revenue | 386 | 4,585 | 2,545 | 33,242 |
| Functional cost of revenue (Note 8) | 752 | 2,773 | 1,796 | 4,812 |
| Gross margin | -94.8% | 39.5% | 29.4% | 85.5% |
| R&D (includes training compute) | 2,275 | 6,338 | 3,594 | 19,240 |
| Sales and marketing (includes free-tier compute) | 163 | 911 | 530 | 6,619 |
| G&A (includes donation matching) | 176 | 1,123 | 349 | 3,831 |
| Bartz settlement | nil | 1,500 | 1,500 | nil |
| Operating loss | (2,980) | (8,060) | (5,224) | (1,260) |
| Fair-value change, notes/derivatives/SAFEs | (5,434) | (34,308) | (20,107) | (94,324) |
| Net loss | (8,309) | (41,965) | (25,107) | (104,039) |
| Adjusted operating income (non-GAAP) | (2,788) | (4,854) | (3,133) | 4,081 |
| Operating cash flow | (5,692) | (2,637) | (2,024) | 6,569 |
| Purchases of property and equipment | (15) | (131) | (111) | (925) |
| Prepayments for leased assets and equipment | nil | (54) | (51) | (1,955) |
| Investing cash flow | (22) | (3,077) | (2,007) | (36,546) |
| Financing cash flow | 7,248 | 19,960 | 18,508 | 110,735 |

- Gross margin = (revenue - functional cost of revenue) / revenue. It is a serving margin. Training compute sits in R&D and free-tier compute in S&M, so the full cost of keeping the models competitive is much higher. On the by-nature line, compute and infrastructure was $18,808m in 9M 2026 (43.4% margin if all of it is subtracted; that is a bound, not a disclosed margin).
- The $104bn net loss is mostly non-cash remeasurement of convertible notes as the private valuation rose. It is not cash burn.
- Adjusted operating income adds back $3.255bn stock compensation and $2.086bn non-cash charitable contributions (9M 2026); both are real economic costs.
- Cash subtotal: $6,569m CFO - $925m equipment - $1,955m prepayments - $88m finance-lease principal = $3,601m. This is not normalised free cash flow: receivables absorbed $7,076m, payables and deferred revenue added $4,377m and $1,702m, and interest income was $2,359m.
- Liquidity (pro forma as adjusted, 30 Sep basis): cash and short-term investments $232,351m after about $4.3bn RSU tax withholding; $14.8bn undrawn revolver; note-purchase capacity $77.0bn falling to about $67bn and equity commitments $5.0bn to $2.5bn when the placement closes. Finance-lease liability $1,674m ($1,950m undiscounted).
- Commitments: about $900.9bn of purchase commitments and leases (including leases not yet commenced), $451.6bn before 31 Dec 2030, $70.7bn in the 12 months after 30 Sep 2026; a further $150-175bn estimated under arrangements without fixed amounts (including $125-150bn of Google TPU compute); $186.2bn subject to termination rights or pre-commencement conditions. Google ($121.3bn, Apr 2026-Jul 2033) and Amazon ($110.0bn, May 2026-Apr 2036) minimums apply regardless of usage and are non-cancelable except for the counterparty's uncured breach. Do not deduct these as debt in a valuation whose cash flows already pay for compute.

## 4. Shares, market value and enterprise value

Primary versus secondary: company gross $79.377bn (956,351,354 x $83); selling holders $1.963bn (no proceeds to Anthropic); concurrent placement 313,253,007 Class N at $83 (about $26.0bn) to Google, NVIDIA, AMD, Broadcom, Micron, Microsoft and TSMC. Combined net proceeds about $104.8bn including the placement (about $117.0bn with the option). Preferred stock and $612.7m of Amazon notes convert into Class A and Class N (292,768,653 Class N from the notes; the YDC synthesis's $579.3m / 276.8m is from an earlier draft).

| Share basis (S05 The Offering and Capitalization) | Shares |
|---|---:|
| Legal outstanding after offering and placement | 13,219,642,276 |
| Less Public Benefit Fund shares (legal, not accounting) | (846,840,960) |
| Accounting outstanding | 12,372,801,316 |
| Options (avg strike $2.91) | 1,774,342,693 |
| RSUs (unvested 1,026,660,010 + post-30-Sep 47,041,287) | 1,073,701,297 |
| Amazon rollover notes, uncapped | 1,547,676,309 |
| Donation-matching Vested Matching Obligation (maximum, contingent) | 553,441,297 |
| Matching issuance after 30 Sep | 27,991,850 |
| Acquisition issuances and holdback | 3,001,035 |
| Gross potential economic shares | 18,199,796,757 |
| Treasury-stock netting at $83 | (62,208,882) |
| Fully diluted, S05 basis at $83 | 18,137,587,875 |

The chair's earlier "about 18.17bn, gap unreconciled" note was superseded: S05's own table reconciles to 18,137,587,875 (seats C and T found it; chair verified). Not counted: 1,920,580,692 shares reserved under the 2026 Equity Incentive Plan (future grants).

| US$bn | Market cap at $83 | EV at $83 | Market cap at $97.17 | EV at $97.17 |
|---|---:|---:|---:|---:|
| Legal shares; rollover notes as a $109.742bn claim | 1,097.2 | 976.3 | 1,284.6 | 1,163.6 |
| Accounting shares; same claim treatment | 1,026.9 | 906.0 | 1,202.3 | 1,081.3 |
| Fully diluted; notes counted as shares, not as debt | 1,505.4 | 1,274.7 | 1,763.3 | 1,532.6 |

EV = market cap + note claim (rows 1-2 only) + $1.674bn finance leases - $232.351bn cash. The fully diluted row at $97.17 uses 18,146,659,603 shares (treasury-stock netting recomputed at the close). Do not add the $109.7bn note value to the fully diluted row; that double counts. Pre-money on legal shares at $83: 11,950,037,915 x $83 = $991.9bn; post-money $1,097.2bn. The option, if exercised, adds 147m shares and $12.2bn gross.

Multiples at the close: diluted EV / trailing revenue ($35.282bn) = 43.4x; diluted EV / $81bn run-rate = 18.9x (run-rate annualises recent usage; it is not guidance).

## 5. Scenarios and reverse valuation

Method (seat C, chair-recomputed): enterprise free cash flow to the firm, US$bn, five annual cash flows at successive 19 Nov anniversaries 2027-2031, 13% discount rate, Gordon terminal value on next-year cash flow, then add $232.351bn cash and $5.163bn option-exercise cash, less $1.674bn finance leases, divided by 18,199,796,755 gross potential economic shares (S05 table's 18,199,796,757 less the 2 non-economic Class T and Class F shares). Revenue paths, cash margins, discount rate and terminal growth are assumptions, not guidance. Cash margins are after training compute, rent, taxes, reinvestment and employee/donation costs. These are fixed-share, fixed-cash sensitivities, not probabilities or price targets.

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue 2027-31, $bn | 90 / 105 / 120 / 130 / 140 | 120 / 170 / 230 / 300 / 380 | 150 / 250 / 400 / 600 / 800 |
| Cash margin | -40% / -25% / -10% / 0% / 10% | -10% / 0% / 10% / 18% / 22% | -5% / 10% / 20% / 27% / 30% |
| Terminal growth | 3.0% | 3.5% | 4.0% |
| PV of 2027-31 cash flows | -53.1 | 83.8 | 298.0 |
| PV of terminal value | 78.3 | 494.3 | 1,505.3 |
| Enterprise value | 25.1 | 578.2 | 1,803.3 |
| Equity value | 261.0 | 814.0 | 2,039.1 |
| Value per share | **$14.34** | **$44.73** | **$112.04** |

Sensitivity: base $55.59 at an 11% discount rate, $37.75 at 15%. About 86% of base enterprise value is terminal.

**Reverse valuation.** Keeping base cash flows for 2027-2030 (-12, 0, 23, 54; PV $38.44bn), 13% discount rate and 3.5% terminal growth, and solving one 2031 cash flow that is both year 5 and the base for terminal growth, the $97.17 close (diluted EV $1,532.634bn) needs 2031 cash flow of (1,532.634 - 38.440) / [(1 + 1.035/0.095) / 1.13^5] = **$231.4bn**: about $1.05tn of revenue at a 22% cash margin, or $771bn at 30%. (Correction: an earlier draft kept the base 2031 cash flow of $83.6bn and solved a separate $245.0bn terminal base, an unexplained jump; fixed after the root integration reviewer flagged it.) Seat T's simpler check (zero interim cash, 10% discount, 20x exit) needs about $123bn of annual cash flow in five years, about $616bn of revenue at 20%. Both say the price assumes Anthropic becomes one of the largest cash generators in the world within about five years.

Peer multiples: S11's peers (SHOP, CRM, UBER, ADP, SNOW, NOW) are an industry tag, not frontier-model comparables, and no seat's peer multiple was verified against original filings. The YDC synthesis's EV/revenue table (Palantir 51.3x, Cloudflare 40.5x, Snowflake 18.3x, NVIDIA 10.1x, Oracle 6.8x, 18 Nov 2026, S&P Global-derived via tako.com) is an unverified lead and is not used as a valuation input.

```valuation-inputs
{
 "scenario": "bear",
 "inputs": {
  "method": "enterprise_fcff",
  "valuation_date": "2026-11-19",
  "timing": "end of each successive valuation-date anniversary, years 1-5",
  "currency": "USD",
  "amount_units": "billions",
  "discount_rate": 0.13,
  "revenue": [
   90,
   105,
   120,
   130,
   140
  ],
  "cash_margin": [
   -0.4,
   -0.25,
   -0.1,
   0.0,
   0.1
  ],
  "terminal_growth": 0.03,
  "cash_and_short_term_investments_pro_forma": 232.351,
  "option_exercise_proceeds": 5.163,
  "finance_lease_liabilities": 1.674,
  "share_count_unscaled": 18199796755,
  "share_basis": "gross potential economic shares per S05 The Offering table before treasury-stock netting; option cash added instead",
  "sourced_inputs": [
   "cash 232.351 (S05 Capitalization, pro forma as adjusted)",
   "option proceeds ~5.163 (1,774,342,693 x $2.91, S05)",
   "finance lease liability 1.674 (S05 Note 7)",
   "shares 18,199,796,755 (S05 Offering table, gross)"
  ],
  "assumed_inputs": [
   "revenue path",
   "cash margins",
   "discount rate",
   "terminal growth"
  ]
 },
 "reported_output": {
  "calculator": "chair Python recomputation of seat C's scenario; Fincept valuation_cashflows not available in this MCP catalogue",
  "periods": [
   {
    "year": 1,
    "date": "2027-11-19",
    "revenue": 90,
    "cash_margin": -0.4,
    "fcff": -36.0,
    "discount_factor": 0.8849557522123894,
    "present_value": -31.85840707964602
   },
   {
    "year": 2,
    "date": "2028-11-19",
    "revenue": 105,
    "cash_margin": -0.25,
    "fcff": -26.25,
    "discount_factor": 0.7831466833737961,
    "present_value": -20.557600438562147
   },
   {
    "year": 3,
    "date": "2029-11-19",
    "revenue": 120,
    "cash_margin": -0.1,
    "fcff": -12.0,
    "discount_factor": 0.6930501622776957,
    "present_value": -8.316601947332348
   },
   {
    "year": 4,
    "date": "2030-11-19",
    "revenue": 130,
    "cash_margin": 0.0,
    "fcff": 0.0,
    "discount_factor": 0.6133187276793768,
    "present_value": 0.0
   },
   {
    "year": 5,
    "date": "2031-11-19",
    "revenue": 140,
    "cash_margin": 0.1,
    "fcff": 14.0,
    "discount_factor": 0.5427599359994485,
    "present_value": 7.598639103992279
   }
  ],
  "pv_explicit_fcff": -53.13397036154824,
  "terminal": {
   "next_year_fcff": 14.42,
   "terminal_value_at_year5": 144.2,
   "discount_factor_year5": 0.5427599359994485,
   "pv_terminal_value": 78.26598277112048
  },
  "enterprise_value": 25.132012409572233,
  "cash_debt_bridge": {
   "cash_and_short_term_investments_pro_forma": 232.351,
   "option_exercise_proceeds": 5.163,
   "finance_lease_liabilities": -1.674,
   "net_adjustment": 235.84
  },
  "equity_value": 260.97201240957224,
  "value_per_share": 14.33928169213625,
  "terminal_share_of_ev": 3.1141948163813047
 }
}
```

```valuation-inputs
{
 "scenario": "base",
 "inputs": {
  "method": "enterprise_fcff",
  "valuation_date": "2026-11-19",
  "timing": "end of each successive valuation-date anniversary, years 1-5",
  "currency": "USD",
  "amount_units": "billions",
  "discount_rate": 0.13,
  "revenue": [
   120,
   170,
   230,
   300,
   380
  ],
  "cash_margin": [
   -0.1,
   0.0,
   0.1,
   0.18,
   0.22
  ],
  "terminal_growth": 0.035,
  "cash_and_short_term_investments_pro_forma": 232.351,
  "option_exercise_proceeds": 5.163,
  "finance_lease_liabilities": 1.674,
  "share_count_unscaled": 18199796755,
  "share_basis": "gross potential economic shares per S05 The Offering table before treasury-stock netting; option cash added instead",
  "sourced_inputs": [
   "cash 232.351 (S05 Capitalization, pro forma as adjusted)",
   "option proceeds ~5.163 (1,774,342,693 x $2.91, S05)",
   "finance lease liability 1.674 (S05 Note 7)",
   "shares 18,199,796,755 (S05 Offering table, gross)"
  ],
  "assumed_inputs": [
   "revenue path",
   "cash margins",
   "discount rate",
   "terminal growth"
  ]
 },
 "reported_output": {
  "calculator": "chair Python recomputation of seat C's scenario; Fincept valuation_cashflows not available in this MCP catalogue",
  "periods": [
   {
    "year": 1,
    "date": "2027-11-19",
    "revenue": 120,
    "cash_margin": -0.1,
    "fcff": -12.0,
    "discount_factor": 0.8849557522123894,
    "present_value": -10.619469026548673
   },
   {
    "year": 2,
    "date": "2028-11-19",
    "revenue": 170,
    "cash_margin": 0.0,
    "fcff": 0.0,
    "discount_factor": 0.7831466833737961,
    "present_value": 0.0
   },
   {
    "year": 3,
    "date": "2029-11-19",
    "revenue": 230,
    "cash_margin": 0.1,
    "fcff": 23.0,
    "discount_factor": 0.6930501622776957,
    "present_value": 15.940153732387
   },
   {
    "year": 4,
    "date": "2030-11-19",
    "revenue": 300,
    "cash_margin": 0.18,
    "fcff": 54.0,
    "discount_factor": 0.6133187276793768,
    "present_value": 33.119211294686345
   },
   {
    "year": 5,
    "date": "2031-11-19",
    "revenue": 380,
    "cash_margin": 0.22,
    "fcff": 83.6,
    "discount_factor": 0.5427599359994485,
    "present_value": 45.37473064955389
   }
  ],
  "pv_explicit_fcff": 83.81462665007857,
  "terminal": {
   "next_year_fcff": 86.52599999999998,
   "terminal_value_at_year5": 910.7999999999998,
   "discount_factor_year5": 0.5427599359994485,
   "pv_terminal_value": 494.34574970829766
  },
  "enterprise_value": 578.1603763583762,
  "cash_debt_bridge": {
   "cash_and_short_term_investments_pro_forma": 232.351,
   "option_exercise_proceeds": 5.163,
   "finance_lease_liabilities": -1.674,
   "net_adjustment": 235.84
  },
  "equity_value": 814.0003763583762,
  "value_per_share": 44.725794871019495,
  "terminal_share_of_ev": 0.8550322192987408
 }
}
```

```valuation-inputs
{
 "scenario": "bull",
 "inputs": {
  "method": "enterprise_fcff",
  "valuation_date": "2026-11-19",
  "timing": "end of each successive valuation-date anniversary, years 1-5",
  "currency": "USD",
  "amount_units": "billions",
  "discount_rate": 0.13,
  "revenue": [
   150,
   250,
   400,
   600,
   800
  ],
  "cash_margin": [
   -0.05,
   0.1,
   0.2,
   0.27,
   0.3
  ],
  "terminal_growth": 0.04,
  "cash_and_short_term_investments_pro_forma": 232.351,
  "option_exercise_proceeds": 5.163,
  "finance_lease_liabilities": 1.674,
  "share_count_unscaled": 18199796755,
  "share_basis": "gross potential economic shares per S05 The Offering table before treasury-stock netting; option cash added instead",
  "sourced_inputs": [
   "cash 232.351 (S05 Capitalization, pro forma as adjusted)",
   "option proceeds ~5.163 (1,774,342,693 x $2.91, S05)",
   "finance lease liability 1.674 (S05 Note 7)",
   "shares 18,199,796,755 (S05 Offering table, gross)"
  ],
  "assumed_inputs": [
   "revenue path",
   "cash margins",
   "discount rate",
   "terminal growth"
  ]
 },
 "reported_output": {
  "calculator": "chair Python recomputation of seat C's scenario; Fincept valuation_cashflows not available in this MCP catalogue",
  "periods": [
   {
    "year": 1,
    "date": "2027-11-19",
    "revenue": 150,
    "cash_margin": -0.05,
    "fcff": -7.5,
    "discount_factor": 0.8849557522123894,
    "present_value": -6.6371681415929205
   },
   {
    "year": 2,
    "date": "2028-11-19",
    "revenue": 250,
    "cash_margin": 0.1,
    "fcff": 25.0,
    "discount_factor": 0.7831466833737961,
    "present_value": 19.578667084344904
   },
   {
    "year": 3,
    "date": "2029-11-19",
    "revenue": 400,
    "cash_margin": 0.2,
    "fcff": 80.0,
    "discount_factor": 0.6930501622776957,
    "present_value": 55.44401298221565
   },
   {
    "year": 4,
    "date": "2030-11-19",
    "revenue": 600,
    "cash_margin": 0.27,
    "fcff": 162.0,
    "discount_factor": 0.6133187276793768,
    "present_value": 99.35763388405904
   },
   {
    "year": 5,
    "date": "2031-11-19",
    "revenue": 800,
    "cash_margin": 0.3,
    "fcff": 240.0,
    "discount_factor": 0.5427599359994485,
    "present_value": 130.26238463986763
   }
  ],
  "pv_explicit_fcff": 298.0055304488943,
  "terminal": {
   "next_year_fcff": 249.60000000000002,
   "terminal_value_at_year5": 2773.3333333333335,
   "discount_factor_year5": 0.5427599359994485,
   "pv_terminal_value": 1505.2542225051372
  },
  "enterprise_value": 1803.2597529540317,
  "cash_debt_bridge": {
   "cash_and_short_term_investments_pro_forma": 232.351,
   "option_exercise_proceeds": 5.163,
   "finance_lease_liabilities": -1.674,
   "net_adjustment": 235.84
  },
  "equity_value": 2039.0997529540316,
  "value_per_share": 112.03969914630134,
  "terminal_share_of_ev": 0.8347406523321373
 }
}
```

The three blocks above are the chair's recomputation of seat C's labelled scenarios. A deterministic `valuation_cashflows` calculator is not exposed in this external Fincept MCP catalogue (searched twice; "Tool not found" for seat C too), so no calculator output exists. Do not read these blocks as calculator results.

## 6. Governance and control

- Delaware public benefit corporation. Directors must balance stockholders' money interests, the interests of people materially affected, and the stated public benefit. Derivative suits to enforce the balancing need holders of at least the lesser of 2% of shares or $2m in market value.
- Class T (one share, held by the Long-Term Benefit Trust) elects a board majority. Class F (one share) carries 50.1% of votes on stockholder matters. Class N is non-voting. Class A holders vote but cannot control the company.
- Controlled company under Nasdaq rules; Anthropic says it will rely on the exemption only for the nominating and corporate governance committee, which will not be fully independent.
- Amazon (14.6%) and Google (13.4%) are large holders; uncapped Amazon conversion would take Amazon to 23.6% of total capital stock. Several placement buyers are also suppliers and customers' channels.
- Equity reserves: 1,920,580,692 shares under the 2026 Equity Incentive Plan; unrecognised stock compensation $24.1bn plus $2.1bn.

## 7. News and legal

- **First session, 19 Nov 2026.** First trade 11:48 ET at $111.50 through the IPO cross; high about $115.10; low $92.72; close $97.17 (+17.1% on $83); volume about 851.8m (Fincept quote; AP, CNBC, CBS, Guardian, UPI via Exa). Nasdaq Composite fell about 2.25% and the S&P 500 about 2% the same day, so part of the fade from the open was market-wide.
- **Department of War dispute.** N.D. Cal. granted Anthropic summary judgment in large part on 27 Aug 2026. On 25 Sep 2026 a split D.C. Circuit panel upheld a separate §4713 supply-chain designation. Anthropic sought rehearing en banc; on 18 Nov the government urged the full court to deny it (Law360; CourtListener docket 26-1049). Pending at the cutoff. A denial would keep the designation; S05 says Anthropic continues to work with government agencies. Federal revenue exposure is not quantified.
- **FTC.** Civil investigative demand received October 2026; scope per S05 only. No allegations are public.
- **Copyright.** Bartz class settlement, $1.5bn, approved July 2026 (expensed in 2025). Other copyright suits continue.
- **Export controls.** Commerce restricted Fable 5 and Mythos 5 in June 2026; Anthropic disabled them for all customers, updated safeguards, and redeployed after Commerce lifted the restrictions.
- **Fincept news feed.** 6 of 10 items for "ANT" were insect stories (ticker collision); not used.

## 8. Short-term view (S2: no assessable setup)

One session of price history, no settled float and no option market. Known supply and demand events:

| Date (2026-27) | Event | Effect |
|---|---|---|
| 20 Nov | Expected closing of offering and placement; the separate 30-day overallotment option is exercisable from the prospectus date, 18 Nov | Confirms cash if closing occurs; option exercise would add 147m shares and $12.2bn |
| about 30 Nov | Nasdaq-100 Fast Entry ranking (day 7, December reference date) | Possible index demand; chair inference of effective date about 21 Dec, not confirmed |
| 13 Dec | Dealer prospectus-delivery period ends | Not a research quiet-period date by itself |
| 14 Dec | Russell additions effective, if eligible (FTSE Russell notice, 13 Nov) | Passive demand |
| 15 Dec | Lock-up release, 303m shares | Supply |
| 5 Jan, 19 Jan, 2 Feb 2027 | Releases of 303m, 353m, 353m | Supply |
| After FY 2026 results | Release of about 1.7bn, then 480m tranches | Large supply |
| Earlier of Q1 2027 results + 2 days or day 180 | Release of about 3.0bn, then 447m tranches | Large supply |

Tradable supply on day one was the 980m IPO shares plus up to 315m existing-holder Class A shares eligible from the first trading day (S05 Shares Eligible for Future Sale); up to 3.4bn more may become eligible before the main lock-up expiry. The 315m is additional eligibility, not the total float, and the sum (about 1.295bn) is eligible supply, not a settled float: affiliate holdings within the IPO shares stay restricted. Unlock dates are potential supply, not certain selling. An S1 or S3 view needs at least: settled float, two to four weeks of trading with volume, borrow cost, options, and the index outcome.

## 9. What would change the verdict

| Move to | Evidence needed |
|---|---|
| L1 (buy candidate) | Both together: (a) validated fundamentals, meaning two or more reported quarters of free cash flow after training compute, prepayments and lease principal, with gross margin holding near 85%; and (b) a valuation refreshed on those fundamentals that sits at or above the price. The current $38-56 base range rests on assumed cash margins, so price alone never triggers L1 |
| L3 (avoid) | Revenue run-rate stalls or falls while minimum compute commitments rise; price cuts compress margins; en banc denial with material federal revenue loss; customer concentration through cloud channels worsens |
| S1 or S3 | Settled float, several weeks of trading data, borrow and options data, index-inclusion confirmation |

## 10. Dissent and disagreement

All five seats chose L2 and S2. Material disagreements were about method, settled as follows:

- **Fully diluted shares.** C and T used S05's own table (18,137,587,875 at $83); G, M and X used gross sums with omissions or slips. S05 table controls.
- **Scenario method.** C used discounted cash flows with a cash bridge; T used discounted exit multiples; G used a discounted model but with arithmetic slips (VERIFICATION.md); X and M used undiscounted multiples on legal shares without the cash bridge. Only C's and T's methods are kept.
- **Export restrictions.** C and T read S05 correctly (lifted, models redeployed); G described them as continuing; M and X used wording that read as still in force.
- **Gross margin.** G's 43.4% "true" margin subtracts all by-nature compute; it is a bound, not a disclosed margin.

## 11. Open unknowns and how each would move the answer

1. Offering closing and option exercise (expected 20 Nov). Not closing would remove the $104.8bn cash and change everything.
2. Normalised free cash flow after training compute. The main driver of L1 vs L3.
3. Exhibit-level terms of the Google, Amazon and Microsoft agreements (true-up mechanics, exceptions). Harsher terms push toward L3.
4. D.C. Circuit en banc outcome and federal revenue at risk.
5. Fed funds rate (S10A errored; not verified).
6. Index inclusion dates (inferred, not confirmed by Nasdaq).
7. Investor's return hurdle, horizon and tolerance for non-voting control structure (not supplied; allocation unassessed).

## Watch

- ANT-W1: 20 Nov 2026, offering and placement closing 8-K or release; option exercise notice within 30 days.
- ANT-W2: about 30 Nov 2026, Nasdaq-100 Fast Entry announcement; 14 Dec Russell addition.
- ANT-W3: 15 Dec 2026, first lock-up release (303m); then 5 Jan, 19 Jan, 2 Feb 2027.
- ANT-W4: D.C. Circuit en banc order, docket 26-1049.
- ANT-W5: First earnings release (FY 2026, expected early 2027): free cash flow after prepayments and lease principal; functional gross margin; run-rate revenue; RPO; commitment table changes.
- ANT-W6: FTC civil investigative demand developments; any new export-control action.
- ANT-W7: Price at or below about $56 (base case at 11%) prompts a valuation refresh only; L1 still needs W5 cash-flow evidence.

## Tools and sources

Live chair calls (chair/tool-calls.md): Fincept get_quote ANT (success), Fincept tool_list x2 (no `valuation_cashflows`), Fincept tool_describe ma_dcf (not used), Fincept get_equity_news (ticker collision), Exa x3 (first day, index inclusion, en banc), Bright Data scrape of the issuer pricing release (success), You.com you-search (search only). No new You.com Finance or Research tasks; one completed deep task reused (TOOL-LEDGER.md). Fincept stayed available through the run.

Primary sources: S05 final prospectus (424B4, accession 0001628280-26-074944), cited by section; W01 issuer pricing release (anthropic.com, 18 Nov 2026); S01 quote; S10B/S10C macro series; CourtListener 26-1049; Law360 18 Nov 2026; FTSE Russell notice 13 Nov 2026; Nasdaq "How Fast Entry Works" 19 Nov 2026. Secondary leads: AP, CNBC, CBS, Guardian, UPI, CNN, Yahoo (first-day figures, cross-checked against the Fincept quote).

## Provenance

- Evidence package `ANT-20261119T225042Z-6c355605`; exported Company-Evidence.json SHA-256 `ea46ee13...70138` (full hash above) verified by chair before use; original evidence hash `c019fb25...b3cd` recorded from the binding, not recomputable from the export.
- Council folder: `council-fincept-932f75fa-d565-4bac-b59c-ff517c1d71c8`. Seats ran read-only in the owned public worktree; git status after all phases shows only the two pre-existing untracked inputs.
- Phase logs: phases/probe-attempt1.log, phases/unknowns-attempt1.log, phases/answer-attempt1.log, phases/review-attempt1.log (seat PIDs, exits and byte counts).
- Review key: review-prompts/KEY.txt. Scorecard: SCORECARD.md. Fact checks: VERIFICATION.md. Tool use: TOOL-LEDGER.md.
