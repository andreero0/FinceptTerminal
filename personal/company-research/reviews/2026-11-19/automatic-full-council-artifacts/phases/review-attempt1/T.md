**Unknowns before ranking:** The answers do not use identical definitions of diluted shares or free cash flow, and the exact economics of Anthropic’s compute contracts remain partly open. The asker would likely recognize that an accurate valuation also depends on the investment horizon and required return, neither of which is supplied. Easy to overlook: the prospectus’s donation-matching figure is a *maximum contingent issuance*, and a lock-up release permits potential sales rather than proving sales will occur.

I resolved the main accounting disputes with bounded searches of **S05**, the final 424B4, and recalculated the disputed sums. I read the brief; I did not conduct live research or paid synthesis. Line numbers below refer to decoded S05 text. This is a review of the claims I checked, not a verification of every statement in the four answers.

### Ranking

1. **D** — Best filing-based share reconciliation, cash-flow caveats and scenario transparency; it also catches the lifted export restrictions. Its intrinsic values remain highly assumption-dependent.
2. **B** — Strong, usable research and correct headline financials; its scenarios use legal shares despite material potential dilution and do not discount the future outcomes.
3. **A** — Useful portfolio triggers and good gross-margin discussion, but its displayed dilution arithmetic, proceeds statement and EV treatment contain material errors.
4. **C** — Ambitious and detailed, but numerous invented or unsupported specifics and accounting errors make its precision unreliable.

### Strongest disagreement

**D is right that S05 supplies a reproducible offer-price dilution reconciliation; the chair’s comparison does not have to remain unresolved on that stated basis.** S05’s “The Offering” table totals **18,137,587,873 economic shares** at $83, including subsequent matching issuance and acquisition holdbacks, and subtracts **62,208,882** shares using the treasury-stock method. The 553.4m matching amount is a maximum contingent issuance, so this does not establish that every possible definition of “fully diluted” equals the press figure. **B’s 18.169bn is a labelled gross approximation; A’s displayed equation does not produce its answer; C’s claimed exact reconciliation is incorrect.** [S05, decoded lines 1373–1469, “The Offering.”]

### Checked claims that are wrong or unsupported

- **A — “$104.8bn IPO + $26bn placement.”** The approximately **$104.8bn is combined net proceeds**, including the placement; adding $26bn again overstates proceeds. S05, “Use of Proceeds.”
- **A — Dilution equation and EV.** Its displayed components are in millions but use `0.047` and `0.553` for buckets listed as **47.041m** and **553.441m**. The printed equation totals **17,568.945m**, not 18,168.8m. Its EV also adds roughly $6bn Amazon note principal after including the conversion shares, counting that claim twice. S05, “The Offering” and “Capitalization.”
- **A — “Pricing ~20 months ahead.”** Doubling annualized revenue does not establish a time horizon without an explicit growth path. S05 supplies the revenue, not that timing.
- **B — Scenario prices as current per-share values.** Dividing future FCF-multiple values by legal shares omits disclosed potential dilution; the comparison also has no discount from the future scenario date. The assumptions are labelled, but the per-share comparison is incomplete. S05, “The Offering”; B §5.
- **C — Precise revenue mix.** Nine-month 2026 consumption was **$26,306m**, subscriptions **$6,936m**, not $26,328m and $6,914m. S05 Note 2, decoded lines 20623–20650.
- **C — Gross margin and expense labels.** The **43.4%** calculation subtracts company-wide compute from revenue, but calling it *true operational gross margin* is unsupported: it excludes other relevant costs. The entire **$19,240m R&D** and **$6,619m sales and marketing** lines are not exclusively training and free-tier compute. S05 Note 8, lines 21962–22015.
- **C — Historical adjusted operating results.** FY2025 and 9M2025 were **$(4,854)m** and **$(3,133)m**, not $(5,402)m and $(3,140)m. S05 adjusted operating reconciliation, lines 8720–8749.
- **C — Cash flow and leases.** The $3.601bn cash subtotal is arithmetically reproducible, but does not establish normalized FCFF: working capital, interest and compensation remain unresolved. **$1.950bn** is *undiscounted finance-lease payments*; the recognized liability is **$1.674bn**. S05 cash-flow statement; Note 7, lines 21575–21629.
- **C — Dilution and scenarios.** Its displayed 18.198bn gross count less its stated 53.137m option adjustment gives **18.145bn**, not an exact 18.140bn, and omits the **1.590m acquisition holdback**. Its bull calculation also fails: $81bn × 1.46⁵ is **$537.34bn**, not $534.57bn. Its bear case appears to subtract cash burn in both interim cash flows and starting cash without identifying separate burn. S05 “The Offering”; C §5.
- **C — Export controls.** It describes continuing restrictions and an international-only shutdown. S05 says the models were disabled for **all** customers, then redeployed after restrictions were lifted. S05, lines 5631–5635.
- **C — Legal and market specifics.** The dealer prospectus-delivery period does **not** establish the claimed research quiet-period expiration or guaranteed analyst coverage. Its 55% enterprise API share is an unverified review-material lead, not demonstrated market leadership; its assertions of 100% compute supply from named hyperscalers and specific 60–80% token-price declines lack support in the passages checked. S05, back-cover delivery language; review material is not a source.
- **C — Other overstatements.** The filing says $451.6bn is expected **before 31 December 2030**, not before 2030. Released lock-up shares are potential supply, not shares certain to enter the market. The PBC derivative-action threshold is the **lesser** of the applicable 2% or $2m tests, contrary to C’s formulation. S05, “Contractual Obligations,” “Shares Eligible for Future Sale,” and lines 6273–6279.

### Checked claims that are correct

- **All four:** L2 and S2 are defensible choices under the supplied evidence; they are judgments, not facts established by the filing.
- **A–D:** S05 Note 8 discloses functional cost of revenue; **$4,812m / $33,242m** implies approximately **85.5%** 9M2026 gross margin. Training and distribution costs limit its use as a full economic margin.
- **B and D:** The legal share count is approximately **13.220bn**, and the accounting count approximately **12.373bn**; the difference is subsidiary-held benefit-fund shares. S05, “The Offering” and “Capitalization.”
- **B and D:** Top-five customers represented approximately **25% of 9M2026 revenue**, while no single customer exceeded 10%. S05, customer concentration risk.
- **D:** The **$1.674bn** finance-lease liability and the correction that the named models were redeployed are supported by S05. The $3.601bn cash bridge is a useful subtotal, subject to D’s stated normalization caveats.

Assumptions I made: I weighted material correctness and reproducible arithmetic above length; D’s filing-basis dilution figure remains a conditional economic estimate, not a prediction of actual issuance.

The unknown that would flip my answer: Evidence that D’s filing-table components materially overlap or cannot become economic shares would change the central reconciliation and could change the ranking.
