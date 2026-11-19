## 1. Verdicts and initial unknowns

Before the verdict, the unknowns were:

- **Undecided:** Ero’s required return, holding period and tolerance for governance that can prioritise public benefit over shareholder returns. Allocation remains unassessed.
- **Unstated but recognisable:** whether “valuation” means basic shares, accounting shares or economic dilution; whether the IPO has actually closed; and whether a trading setup requires executable intraday data.
- **Potentially overlooked:** supplier financing, donation-matching dilution, acquisition holdbacks, and the difference between an excellent reported gross margin and cash generation after continually replacing models and infrastructure.

S05 resolves the share-count discrepancy more completely than the chair’s summary suggests. It does **not** establish sustainable future free cash flow.

**Long-term — L2, watchlist and wait; medium confidence:** exceptional growth, but $97.17 requires demanding cash-generation assumptions.

**Short-term — S2, no assessable setup yet; high confidence:** one session establishes returns and reference prices, but the supplied evidence does not establish an executable trading edge.

## 2. Identity, listing and evidence binding

The security is **Anthropic, PBC, CIK 2130357, ANT Class A common stock, Nasdaq Global Select Market, USD**. S05’s cover confirms approval to list and the $83 offer; the issuer’s 18 November announcement specifies trading beginning 19 November. S01 records the 19 November regular-session close at **$97.17, 21:00:01 UTC**. S00’s “unverified” listing flag is therefore stale. [Issuer pricing announcement, 18 November 2026](https://www.anthropic.com/news/anthropic-prices-initial-public-offering).

I read the brief fully and independently computed these matching SHA-256 hashes:

| Bound item | SHA-256 |
|---|---|
| RESEARCH-BRIEF.txt | `8e60dff77d8e4c37bcb36486c01611bcf7c001a305c0e90a3bf1c5eb71fe7fd2` |
| Company-Evidence.json | `ea46ee132023c423cd11467e1a4e10491bf5a4d504a13a5976571871e9f70138` |
| Original collection, provenance only—not recomputed | `c019fb25e9c423f7d3f2675a1983411cb7f23c4036e85d5019cb0599a5e4b3cd` |

Request: `932f75fa-d565-4bac-b59c-ff517c1d71c8`; package: `ANT-20261119T225042Z-6c355605`. Valuation date: **19 November 2026**. Archived evidence was assembled at 22:50 UTC; live checks extended through approximately 23:31 UTC.

**Citation convention:** S05 references below identify sections and line numbers in its decoded `data.data.text`, rather than physical JSON lines. The [final 424B4, filed 19 November](https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm) is the controlling financial source.

Tools actually used: read-only Python through `exec_command`; Exa `web_search_exa`; Bright Data `scrape_as_markdown`; Fincept `tool_list` and `tool_describe`; and `web.run` for the FTSE Russell PDF after Bright Data rejected its binary format. Fincept returned **“Tool not found”** for `valuation_cashflows`; arithmetic below was independently calculated in Python. No paid synthesis was started. The embedded YDC task `170f289f-3315-47a0-91d2-0a194beefaf4`, originally **deep**, supplied leads only.

## 3. Business and economics

Anthropic sells access to Claude models through its platform, cloud marketplaces and applications including Claude Code and Claude.ai. Customers select models according to capability, speed and cost.

| Revenue characteristic | Verified evidence |
|---|---|
| Consumption-based, 9M26 | $26.306bn, 79.1% |
| Subscription-based, 9M26 | $6.936bn, 20.9% |
| Geography, 9M26 | US $23.470bn; international $9.772bn |
| Customer concentration | No customer exceeded 10% of 9M26 revenue |
| Distribution concentration | Cloud marketplaces generated 44% of 9M26 revenue and represented 52% of receivables |
| Contracted future revenue | $13.8bn remaining performance obligations at 30 September; approximately 75% expected within twelve months |

Sources: S05 Note 2, L20593–20679; MD&A, L7661–7665; Note 1, L20054–20072. Remaining performance obligations mean contracted revenue still to be earned; they are distinct from management’s annualised usage metric.

Customer adoption is substantial: customers spending at least $100,000 over twelve months increased from approximately 1,500 at December 2025 to over 11,900 at September 2026. However, more than 80% of Q3 revenue came from model versions released within six months. Continuous research spending is therefore central to maintaining demand, not an obviously removable startup expense. [S05 MD&A, L7640–7674.]

**Pricing power remains conditional.** Management reports lower customer costs per task—approximately 25% for Fable 5.1 and 40% for Opus 5.5—through combined price reductions and efficiency improvements. That supports customer value, but does not prove durable ability to raise prices. Integration into workflows creates switching friction; OpenAI, Google, open models and competing applications can still pressure prices and utilisation. [S05 Business, L11311–11319 and L12300–12324.]

Reported gross margin excludes training compute in research and development, free-tier compute and channel-partner costs in sales and marketing. Thus **85.5% gross margin is not an 85.5% margin after maintaining the product and distribution system**. [S05 Note 8, L21962–22015.]

Macro transmission is concrete:

- S10B’s 18 November Treasury yields—2-year **4.80%**, 10-year **5.07%**—raise financing costs and the return investors require from distant profits.
- September CPI was **3.72% year over year**; October’s comparison and the policy rate are unverified in this package.
- Power, construction and accelerator shortages can delay capacity or increase costs while contractual obligations remain.
- International revenue exposes demand to currency and export restrictions.
- Government restrictions can affect both direct procurement and customers serving government.

These channels inform the slower-growth and lower-margin scenarios below.

## 4. Financials, cash flow and liquidity

**USD millions; parentheses indicate losses or cash outflows.** Annual periods end 31 December; 9M26 ends 30 September and is unaudited.

| Metric | FY2024 | FY2025 | 9M2026 |
|---|---:|---:|---:|
| Revenue | 386 | 4,585 | 33,242 |
| Functional cost of revenue | 752 | 2,773 | 4,812 |
| Derived gross profit | (366) | 1,812 | 28,430 |
| Derived gross margin | (94.8%) | 39.5% | 85.5% |
| Research and development | 2,275 | 6,338 | 19,240 |
| Sales and marketing | 163 | 911 | 6,619 |
| General and administrative | 176 | 1,123 | 3,831 |
| Bartz settlement expense | — | 1,500 | — |
| Operating loss | (2,980) | (8,060) | (1,260) |
| Net loss | (8,309) | (41,965) | (104,039) |
| Operating cash flow | (5,692) | (2,637) | 6,569 |
| Cash purchases of property/equipment | (15) | (131) | (925) |
| Equipment/leased-asset prepayments | — | (54) | (1,955) |
| Finance-lease principal paid | — | — | (88) |
| Investing cash flow | (22) | (3,077) | (36,546) |
| Financing cash flow | 7,248 | 19,960 | 110,735 |
| Cash plus short-term investments, period-end | 3,141 | 20,277 | 131,845 |

Sources: S05 statements, L18588–18861 and L19681–19910; functional expenses, L21962–22008. Gross margin equals `(revenue − cost of revenue) ÷ revenue`. Grant Thornton audited 2024; EY audited 2025, both with fair-presentation opinions under US GAAP. These opinions do not audit the nine-month figures or establish effective internal controls. [L18434–18584.]

The enormous net loss is not equivalent to cash burn. Nine-month losses include **$94.324bn** of convertible/derivative remeasurement and **$10.277bn** of other financial-instrument adjustments. Nevertheless, adjusted operating income of **$4.081bn** excludes $3.255bn stock compensation and $2.086bn donation-matching expense. Those exclusions matter economically. [L8720–8837; L19713–19732.]

A more useful cash bridge is:

`$6.569bn CFO − $0.925bn equipment − $1.955bn prepayments − $0.088bn lease principal = $3.601bn.`

That is **not normalised free cash flow**. CFO includes working-capital timing and investment income. Receivables absorbed $7.076bn, while payables/other liabilities contributed $4.377bn and deferred revenue $1.702bn. Interest income was $2.359bn. Noncash finance-lease additions were $1.759bn, with another $345m of equipment acquired but unpaid. [S05 cash-flow statement; Note 8, L21872–21956.]

Subtracting interest income, stock compensation and donation expense from that cash subtotal gives an illustrative **negative $4.099bn economic-cost sensitivity**, not another cash-flow measure. Interest income is not verified cash interest received, and existing awards must not also be charged again after counting their dilution.

Liquidity after closing is **pro forma**, not confirmed cash on 19 November:

- Cash/investments: **$232.351bn**, already reflecting approximately $4.3bn RSU withholding.
- Undrawn revolving availability: approximately **$14.8bn**; no borrowings, $205m letters of credit.
- Conditional note capacity falls from $77bn to approximately **$67bn**, and equity commitments from $5bn to **$2.5bn**, upon placement closing.

Sources: S05 Capitalization, L6881–6896; MD&A, L7411–7422 and L9573–9604.

Commitments dwarf historical spending:

| Commitment category | USD bn |
|---|---:|
| Aggregate commitments, including subsequent agreements/uncommenced leases | 900.9 |
| Expected before end-2030 | 451.6 |
| Expected twelve months after September 2026 | 70.7 |
| Additional estimated arrangements without fixed-dollar commitments | 150–175 |
| Portion of $900.9bn subject to termination rights/pre-commencement conditions | 186.2 |

These amounts overlap; they must not be added indiscriminately. Crucially, S05 already specifies minimum Microsoft, Google and Amazon spending **regardless of usage**. Detailed exhibits remain unverified, but the existence of take-or-pay exposure is established. [MD&A, L10125–10256.]

## 5. Shares, market capitalisation, enterprise value and scenarios

The IPO contains **956.351m primary shares** and **23.649m secondary shares**. At $83:

- Company gross proceeds: `956.351354m × $83 = $79.377bn`.
- Selling-holder gross proceeds: `23.648646m × $83 = $1.963bn`; none goes to Anthropic.
- Placement: `313.253007m × $83 ≈ $26bn`.
- Combined company net proceeds: approximately **$104.8bn**, or $117bn with the option.

“Class N conversion” means preferred stock and specified Amazon notes converting **into** Class N. Class N does not automatically become Class A at the IPO. [S05 cover; Offering, L1285–1316.]

### Reconciled share count

**Millions of economic shares; no option exercise by underwriters assumed.**

| Component | Shares |
|---|---:|
| September-based pro forma legal A + N | 13,219.642 |
| Less subsidiary-held benefit-fund shares | (846.841) |
| Accounting outstanding A + N | **12,372.801** |
| Add back fund shares for eventual external economic exposure | 846.841 |
| Options, gross | 1,774.343 |
| Remaining and subsequent RSUs | 1,073.701 |
| Amazon rollover conversion | 1,547.676 |
| Vested donation-matching obligation | 553.441 |
| Subsequent matching shares already issued | 27.992 |
| Acquisition issuances | 1.411 |
| Acquisition holdback | 1.590 |
| Gross potential economic shares | **18,199.797** |
| Treasury-stock reduction at $83 | (62.209) |
| Fully diluted economic shares at $83 | **18,137.588** |

**The chair’s unresolved 18.17bn-versus-18.14bn discrepancy is reconcilable.** S05’s own table totals:

`7,585,256,149 + 7,766,496,616 + 1,712,133,811 + 1,073,701,297 = 18,137,587,873 economic shares.`

The two Class T/F shares have no economic rights. The table includes acquisition holdbacks and subsequent matching issuances omitted from the chair’s approximation, then deducts option exercise proceeds through the treasury-stock method. [S05 Offering, L1373–1464.]

This method assumes exercise proceeds repurchase shares at the valuation price. At $97.17, the same approximately $5.163bn exercise proceeds imply **18.146660bn** diluted shares. Unallocated equity-plan reserves are additional potential dilution, not outstanding awards.

### Market-value bridge

**USD billions; cash $232.351bn; finance-lease debt $1.674bn.**

| Share/claim basis | Market cap at $83 | EV at $83 | Market cap at $97.17 | EV at $97.17 |
|---|---:|---:|---:|---:|
| September-based legal shares; rollover notes retained as book-value claim | 1,097.230 | 976.295 | 1,284.553 | 1,163.618 |
| Accounting shares; same claim convention | 1,026.943 | 906.008 | 1,202.265 | 1,081.330 |
| Fully diluted, rollover notes converted | **1,505.420** | **1,274.743** | **1,763.311** | **1,532.634** |

First two EV columns use `market cap + $109.742bn rollover carrying value + $1.674bn leases − $232.351bn cash`. They are **book-claim comparisons**, not complete diluted valuations.

The preferred diluted bridge is:

`$1,763.311bn + $1.674bn − $232.351bn = $1,532.634bn EV.`

The notes are counted in shares here, so their liability is not added again. Operating leases remain operating costs. Sources: S05 Capitalization, L6889–6929; Note 7, L21575–21629.

The legal share basis precedes $105.377bn gross primary/placement issuance: `11.950038bn × $83 = $991.853bn` pre-money, versus $1,097.230bn post-money. Subsequent issued shares and broader dilution are captured in the final diluted reconciliation.

The 147m-share option would add `147m × $83 = $12.201bn` cash and 147m shares. Neither exercise nor funding is assumed confirmed.

S01’s $1.272tn market cap fails its own share arithmetic; S02’s $343.2bn EV is unusable. Verified trailing revenue is `33.242 + 4.585 − 2.545 = $35.282bn`, making diluted closing EV **43.44× trailing revenue**, or **18.92× management’s $81bn October run rate**. The latter annualises recent activity; it is not guidance or contracted annual sales.

### Bear/base/bull valuation

These are **my assumptions**, not company guidance or consensus. No peer multiple is imported from unverified YDC estimates.

Method: enterprise cash-flow valuation, USD billions, payments on successive **19 November 2027–2031 anniversaries**. All cases assume a **13% discount rate**. Cash margins include training, operating rent, taxes, reinvestment, working capital and future employee/donation costs; they exclude financing payments. Existing finance-lease debt is deducted separately.

The fixed denominator is **18,199,796,755 gross potential shares**. Add option exercise cash instead of using treasury-stock dilution:

`Cash bridge = 232.351 + 5.163 − 1.674 = $235.840bn.`

| Assumed input | Bear | Base | Bull |
|---|---|---|---|
| Annual revenues, 2027–2031, $bn | 90 / 105 / 120 / 130 / 140 | 120 / 170 / 230 / 300 / 380 | 150 / 250 / 400 / 600 / 800 |
| Cash margins | −40% / −25% / −10% / 0% / 10% | −10% / 0% / 10% / 18% / 22% | −5% / 10% / 20% / 27% / 30% |
| Resulting cash flows, $bn | −36 / −26.25 / −12 / 0 / 14 | −12 / 0 / 23 / 54 / 83.6 | −7.5 / 25 / 80 / 162 / 240 |
| Perpetual growth | 3% | 3.5% | 4% |
| Economic interpretation | Price pressure and unused capacity | Enterprise expansion with improving utilisation | Dominant platform and exceptional efficiency |

For each case:

`EV = Σ[annual cash flow ÷ 1.13^year] + [2031 cash flow × (1+g) ÷ (13%−g)] ÷ 1.13^5.`

| Arithmetic, $bn except per share | Bear | Base | Bull |
|---|---:|---:|---:|
| Present value of five annual cash flows | −53.134 | 83.815 | 298.006 |
| Terminal EV calculation | 14×1.03/.10 = 144.200 | 83.6×1.035/.095 = 910.800 | 240×1.04/.09 = 2,773.333 |
| Discounted terminal EV | 78.266 | 494.346 | 1,505.254 |
| Total EV | 25.132 | 578.160 | 1,803.260 |
| Equity value: EV + 235.840 | 260.972 | 814.001 | 2,039.100 |
| Per share: equity ÷ 18.199797bn | **$14.34** | **$44.73** | **$112.04** |

These are fixed-share, fixed-cash sensitivities. They are not contract-by-contract forecasts, liquidation floors or probability-weighted targets. Base value changes to **$55.59 at 11%** discounting and **$37.75 at 15%**. About 86% of base operating value comes from the terminal period.

**Reverse valuation:** retain base interim cash flows and 3.5% terminal growth. The closing price requires:

`Required 2031 cash flow = (1,532.634 − 83.815) × 1.13^5 × .095 ÷ 1.035 = $245.013bn.`

That means **$1.114tn revenue at a 22% cash margin**, **$816.7bn at 30%**, or a **64.5% cash margin on base-case $380bn revenue**. This is a conditional hurdle, not a prediction.

## 6. Governance

The PBC must balance stockholder interests, affected stakeholders and its public-benefit purpose. The LTBT’s single Class T share generally elects/removes a board majority. Founder LLC’s Class F share controls **50.1% of general voting power**; Class A has one vote per share, Class N none ordinarily, and Class E has limited voting but no economic rights. [S05 cover, L12–31.]

Investors cannot assume conventional shareholder primacy or an effective takeover remedy. Conversely, institutional independence is not absent: the board majority and audit/compensation committees are independent; the expected controlled-company exemption concerns the nominating/governance committee. [L763–773.]

Approximately 15.5bn share equivalents face staged restrictions of up to 180 days, or 365 days for specified holders. Placement shares are restricted securities without underwriter lock-ups; that does not make them immediately freely tradable. [L1205–1225; L1101–1112.]

## 7. News and unresolved events

Within **13–19 November**:

- **13 November:** FTSE Russell published a conditional fast-entry notice.
- **17–19 November:** S08 records amended registration, pricing and final prospectus filings.
- **18 November:** the issuer priced the upsized $83 offering.
- **19 November:** ANT opened at $111.50 and closed at $97.17. CNBC also reported protests and proposed AI-financing disclosure legislation. These establish events and proposals, not demonstrated revenue damage. [CNBC, updated 19 November](https://www.cnbc.com/2026/11/19/anthropic-ipo-ant-live-updates.html).

Older matters remain material:

- **Government:** the August California judgment largely favoured Anthropic; the September D.C. Circuit decision upheld the separate Section 4713 designation. Rehearing was pending. These outcomes cannot be compressed into “Anthropic won.” [S05 Risk Factors, L4166–4196.]
- **Export controls:** the chair’s abbreviated wording needs clarification. S05 explicitly states the models were redeployed after safeguards changed and Commerce lifted restrictions. Recurrence is the risk, not a verified continuing shutdown. [L5631–5638.]
- **FTC:** October’s investigative demand asserts no claims; it is an investigation, not a finding of misconduct. [L12600–12605.]
- **Copyright:** the $1.5bn Bartz settlement was approved in July; $450m remained accrued at September. Other cases remain unresolved. [Note 13, L23685–23705.]

Closing and placement funding remain unconfirmed by an issuer closing announcement in the evidence I verified.

## 8. Short-term assessment

First-session arithmetic:

| Observation | Calculation/result |
|---|---|
| Offer to close | 97.17/83 − 1 = **+17.07%** |
| Opening cross to close | 97.17/111.50 − 1 = **−12.85%** |
| High to close | 97.17/115.10 − 1 = **−15.58%** |
| Chair’s live quote | High $115.10; low $92.72; volume 851.8m |

The opening-cross and high/low observations are different from returns available to an IPO allocation. Broad technology stocks also fell; unmatched benchmark windows cannot establish company-specific causation.

$92.72, $111.50 and $115.10 are reference levels, not established support/resistance. There is no supplied multi-session volatility history, executable spread/depth, volume profile, verified options chain, borrow cost or settled short-interest observation. Missing data do not mean zero short interest or no options.

Supply dates are more concrete: up to **303m shares on 15 December**, **303m on 5 January**, **353m on 19 January**, **353m on 2 February**, followed by earnings-linked releases. [S05, L16752–16885.]

Nasdaq’s methodology supports a **conditional 21 December** inclusion inference following seventh-trading-day evaluation on 30 November; low-float weighting is capped using three times free float. [Nasdaq methodology explanation](https://www.nasdaq.com/newsroom/how-fast-entry-works). Russell specifies **14 December**, if eligible. [FTSE Russell notice, 13 November](https://research.ftserussell.com/products/index-notices/home/getnotice/?id=2622497). Neither is a guaranteed buying flow of a known size.

A customary quiet-period calculation suggests approximately 14 December, but it is unverified. S&P inclusion is not an established near-term catalyst.

## 9. Main reasons, contrary evidence and biggest risk

**Reasons to wait:** demanding reverse valuation; rapidly expanding fixed commitments; recurring model-development requirements; and substantial economic dilution with limited outside voting power.

**Strongest contrary evidence:** revenue increased from $2.545bn to $33.242bn between comparable nine-month periods, functional gross margin improved sharply, customers diversified, and operating cash flow became positive. Further efficiency gains could make present scenarios too conservative.

**Biggest risk:** durable spending obligations meet reversible customer usage. That can turn a pricing or utilisation disappointment into both cash burn and further financing dilution.

| Earlier report/lead | Assessment against original evidence |
|---|---|
| Functional gross margin unavailable | Incorrect: Note 8 supplies the costs, L21962–22015 |
| Additional unspecified commitments $125–150bn | Incomplete: total excluded estimate is $150–175bn, L10125–10130 |
| YDC Amazon conversion $579.3m/276.8m shares | Stale: final terms are $612.7m/292.769m shares, L1299–1304 |
| Chair’s exact dilution unresolved | Resolved on the filing’s stated basis by L1373–1458 |

The earlier report’s 17:35 UTC cutoff predates the close; later prices are updates, not evidence of earlier error.

## 10. Monitoring

| Metric | Dated baseline | Why it matters | Next evidence / thesis change |
|---|---|---|---|
| GAAP revenue and usage quality | 9M26 $33.242bn; October run rate $81bn | Tests durability | FY26 results; distinguish recurring growth from annualised bursts |
| Cash after infrastructure spending | 9M26 subtotal $3.601bn before normalisation | Tests self-funding | Reconcile taxes, prepayments, leases and compensation |
| Capacity commitments/utilisation | $900.9bn aggregate; $70.7bn next twelve months | Downside rigidity | Delivery, cancellation and utilisation disclosures |
| Funding | $232.351bn pro forma cash/investments | Establishes usable liquidity | Closing release; option exercise; updated balance sheet |
| Dilution | 18.1376bn at offer-price treasury-stock basis | Determines value per share | Award grants, matching issuances and Amazon conversions |
| Government access | Section 4713 upheld; rehearing pending | Procurement/channel demand | Court decision and disclosed customer effects |
| Tradable supply | 303m potentially released 15 December | Near-term selling capacity | Actual registrations, sales and liquidity |
| Price versus business evidence | $97.17 close; base sensitivity $44.73 | Required return | Reassess L1 around $35–40 **with** improved cash evidence; L3 if obligations outrun durable demand |

## 11. Assumptions and verdict-changing unknowns

Assumptions I made: Closing occurs on stated terms without the option; September-based adjusted cash approximates the valuation-date starting balance; disclosed contingent awards ultimately dilute; all forecast revenues, cash margins and discount rates are my assumptions. No allocation is assessed.
The unknown that would flip my answer: **Long-term:** sustainable cash generation after training and infrastructure commitments—credible evidence supporting the reverse-valuation hurdle could move L2 to L1; persistent failure could move it to L3. **Short-term:** an observable, executable trading edge with verified liquidity and defined invalidation could move S2 to S1.
