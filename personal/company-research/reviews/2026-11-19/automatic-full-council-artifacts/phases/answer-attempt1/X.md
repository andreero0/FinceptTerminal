## Unknowns in this question (before the answer)

**Still undecided**
- Whether the IPO and concurrent placement actually closed (expected 20 Nov 2026) and whether the 147m greenshoe is exercised.
- Normalised free cash flow after training compute, lease/equipment prepayments, finance-lease principal and SBC cash settlement — the figure that would justify any intrinsic price.
- Exhibit-level take-or-pay / termination economics inside the ~$900.9bn commitments.
- D.C. Circuit en banc outcome on the Department of War FASCSA designation and any lasting federal-procurement effect.
- Exact free-float and index-inclusion decisions (Nasdaq-100 Fast Entry, Russell) until official notices.
- Ero’s horizon, return hurdle and tolerance for non-voting / PBC / controlled governance (allocation intentionally unassessed).

**Asker would recognize but did not state**
- Portfolio sizes, existing AI exposure, tax lot, and whether “around the current price” means the $97.17 close, the $111.50 open, or the $83 offer.
- That Class A is economically the public float but **not** control stock; Class F + Class T dominate governance.
- That provider quote fields (S01/S02 market cap / EV / shares) are not reliable for this issuer and must be rebuilt from the 424B4.
- That “fully diluted $1.5–1.8T” headlines use different share bases than “legal outstanding” or “accounting outstanding.”

**Nobody may have considered**
- Functional gross margin (~85.5% in 9M 2026) **overstates** unit economics because training compute sits in R&D and free-tier compute in S&M (S05 Note 8 footnotes).
- Amazon rollover notes at **$109.7bn fair value** on the pro forma balance sheet vs **~$5.6bn principal** after the $612.7m conversion — treating FV as “debt” for EV without also counting conversion shares double-counts or misstates leverage.
- Day-1 lock-up leakage of up to ~315m Class A plus unlocked-but-restricted placement shares can dominate any “technical” setup before a second session exists.
- S11 “peers” (SHOP, CRM, UBER, ADP, SNOW, NOW) are industry-tag peers, not frontier-model comps.

**Resolved from bound evidence (how)**
- Identity/listing, offer terms, financials, share bases, CoR/gross margin, commitments, lock-ups, governance, DoW/FTC/Bartz: verified in S05 424B4 text (`complete: true`, accession 0001628280-26-074944).
- First-session close $97.17: S01 + Exa search corroboration (CNBC/AP/WSJ snippets).
- Chair “Unknowns resolved” items checked against S05 for figures used below; Amazon conversion **$612.7m / 292,768,653** used (not the stale YDC $579.3m / 276.8m).
- S01 market cap and S02 EV **rejected** as arithmetic/basis failures (shown in §5).

**Tools used this seat:** read-only Python extracts of `RESEARCH-BRIEF.txt` and `Company-Evidence.json`; **Exa `web_search_exa`** once for IPO day-1 reporting. Embedded YDC task `170f289f-…` used only as untrusted competition leads. **No** new You.com Finance/Research, Perplexity/Exa deep research, or Bright Data call. Fincept MCP valuation/quote tools were **not present** in this session’s tool catalogue (coverage incomplete vs RESEARCH-BRIEF preference); S01 is the bound quote.

---

# ANT council answer (valuation date 19 Nov 2026, USD)

### 1. Verdicts

- **Long-term portfolio: L2** — keep on a watchlist; do not initiate/accumulate around $97.17 until closing is confirmed and either price retests nearer the $83 offer area **or** FY2026/Q1’27 results show durable cash conversion after training compute. Confidence: **medium**.
- **Short-term portfolio: S2** — no assessable trading setup after one session (no usable history for returns/technicals/options/short interest). Confidence: **high**.

Evidence that would move L2→L1: sustained Run-Rate Revenue progress with rising **operating** cash generation after prepayments/leases, and/or a multi-week drawdown toward ~$83–90 without thesis break. L2→L3: closing failure, adverse DoW en banc with clear procurement freeze, or disclosure that a large slice of the $900.9bn is hard take-or-pay with weak terminability. S2→S1: several sessions of volume/float data, listed options, and a defined catalyst (e.g., confirmed index add with measurable free-float). S2→S3: if float dynamics (staged unlocks) make any discretionary trade structurally adverse for Ero’s risk budget.

### 2. Identity and listing check

| Item | Value | Source |
|---|---|---|
| Issuer | Anthropic, PBC (Delaware public benefit corporation) | S05 cover; S00 |
| CIK | 2130357 | S00; S05 |
| Ticker / class / exchange | ANT; Class A common; Nasdaq Global Select | S05: “approved to list… under the symbol ‘ANT’” |
| Currency | USD | S01; S05 |
| IPO price / size | $83.00; 980,000,000 Class A (956,351,354 primary; 23,648,646 secondary); 147,000,000 option | S05 offering table / cover |
| First trading day | 19 Nov 2026 | QUESTION settled item 2; S07; Exa/CNBC |
| Regular-session close | $97.17 at 2026-11-19T21:00:01+00:00 | S01 |
| Bound hashes | RESEARCH-BRIEF `8e60dff7…7fd2`; export `ea46ee13…0138`; original evidence (provenance) `c019fb25…b3cd` | shell sha256 match on export + brief |

**Package error caught:** S00 `listing_status: unverified` is extractor lag, not non-listing — contradicted by S05 cover language and live trading in S01.

### 3. Business and economics

Anthropic builds frontier AI models and sells access mainly as metered “pay-for-intelligence” (tokens) plus subscriptions (Claude.ai / seats). Products span the Claude Platform/API and apps (Claude Code, Cowork, Claude.ai, Security, Duet, Tag, Design, Science) aimed at enterprises (S02 description; S05 business sections).

**Revenue mix (S05 MD&A):**

| Period | Consumption | Subscription |
|---|---|---|
| 2024 | $288m (75%) | $98m (25%) |
| 2025 | $3.8bn (83%) | $789m (17%) |
| 9M 2026 | $26.3bn (79%) | $6.9bn (21%) |

**Concentration:** no customer >10% of 9M 2026 revenue; top five ≈25% of 9M 2026 revenue (S05). CSP marketplaces were 44% of 9M 2026 revenue and 52% of net receivables at 30 Sep 2026 — channel concentration, not single-customer concentration. Run-Rate Revenue (non-GAAP operating metric: 28-day consumption ×13 + monthly subscriptions ×12) ≈ **$81bn** at 31 Oct 2026, up $10bn from 30 Sep (S05). Models released in the prior six months were >80% of Q3 2026 revenue — high product refresh dependence.

**Gross margin from functional cost of revenue (S05 Note 8 “Supplemental Operating Expense Information”):**

| Period | Revenue ($m) | Cost of revenue ($m) | Gross margin |
|---|---:|---:|---:|
| 2024 | 386 | 752 | **−94.8%** |
| 2025 | 4,585 | 2,773 | **39.5%** |
| 9M 2025 | 2,545 | 1,796 | **29.4%** |
| 9M 2026 | 33,242 | 4,812 | **85.5%** |

S05 states substantially all CoR is **customer-serving** compute; training compute is in R&D ($19,240m in 9M 2026) and free-tier compute in S&M. Nature-basis income statement shows compute & infrastructure $18,808m in 9M 2026. So 85.5% is a **serving-gross** margin, not a full-stack margin.

**Commitments:** ≈$900.9bn aggregate purchase commitments and leases (incl. not-yet-commenced), mostly compute; ≈$451.6bn before 31 Dec 2030; ≈$70.7bn due in the 12 months after 30 Sep 2026; further estimated **$150–175bn** without fixed dollar commitments; ≈**$186.2bn** subject to exercisable termination rights or pre-commencement contingencies (S05). Pricing power: usage pricing by model + committed spend contracts; competition from OpenAI, Google and other frontier/open-weight providers (S05 Competition). Untrusted YDC lead: Menlo-style enterprise API share claims — not verified here.

**Macro channels:** Treasury curve 18 Nov 2026 — 3m 4.34%, 2y 4.80%, 10y 5.07%, 30y 5.41% (S10B); CPI +3.72% y/y Sep 2026 (S10C); fed funds **unavailable** (S10A error). Higher real rates raise the hurdle for a multi-trillion growth equity. Export controls: Commerce restrictions on Fable 5 / Mythos 5 (disabled until lifted) (S05). Government: Feb 2026 directive / DoW supply-chain designation; N.D. Cal. largely favorable; D.C. Circuit 2-1 upheld §4713 designation; en banc pending (S05). Energy/power is embedded in the compute-commitment stack.

### 4. Financials (S05 Summary Consolidated Financial Data; cash flows F-pages)

**Income statement (US$ millions):**

| | 2024 | 2025 | 9M 2025 | 9M 2026 |
|---|---:|---:|---:|---:|
| Revenue | 386 | 4,585 | 2,545 | 33,242 |
| Operating loss | (2,980) | (8,060) | (5,224) | (1,260) |
| FV change notes/deriv/SAFEs | (5,434) | (34,308) | (20,107) | (94,324) |
| Other exp., net (in total other) | — | (8) | (3) | (10,397) |
| Net loss | (8,309) | (41,965) | (25,107) | (104,039) |
| SBC in personnel note | 192 | 1,200 | 591 | 3,300 |
| Adj. operating income (non-GAAP) | (2,788) | (4,854) | (3,133) | **4,081** (12% adj. margin) |

S02 “total_revenue” $35.28bn is TTM-like (9M26 33,242 + Q4’25 2,040), **not** a fiscal-year figure.

**Cash flow (US$m):**

| | 2024 | 2025 | 9M 2026 |
|---|---:|---:|---:|
| Operating | (5,692) | (2,637) | **+6,569** |
| Investing | (22) | (3,077) | **(36,546)** |
| — of which ST investments purchases | — | (3,082) | (40,318) |
| — PPE purchases | (15) | (131) | (925) |
| — leased-asset/equipment prepayments | — | (54) | (1,955) |
| Financing | 7,248 | 19,960 | **+110,735** |

CFO − PPE is **not** FCFF: 9M26 investing is dominated by short-term investment purchases plus prepayments. Unrecognised SBC: $24.1bn RSUs (~2.0 years) + $2.1bn other (S05 pro forma EPS notes).

**Liquidity / debt after IPO (pro forma as adjusted, 30 Sep 2026 basis, S05 Capitalization / balance sheet):** cash, cash equivalents & ST investments **$232,351m**; convertible notes payable **$109,742m** (fair value of Amazon **rollover** notes remaining); total indebtedness principal was **$6.2bn** Amazon notes at 30 Sep before **$612.7m** converted into **292,768,653** shares — residual principal ≈ **$5.6bn**. Net proceeds ≈ **$104.8bn** (IPO + $26.0bn Class N placement to Google, NVIDIA, AMD, Broadcom, Micron, Microsoft, TSMC; 313,253,007 shares at $83); ≈**$117.0bn** if option exercised. Closing expected 20 Nov — **not confirmed** in this package.

### 5. Share count and valuation

**Primary vs secondary / placement:** company sells 956,351,354 Class A; selling holders 23,648,646; concurrent Class N placement 313,253,007 at $83 (S05). Preferred + Amazon notes convert into the pre-offer Class N/A base (“Class N conversion” in the answer shape = that conversion, **not** Class N converting away at IPO; Class N is non-voting and converts to Class A only on specified transfers — S05 Description of Capital Stock; chair item 0 verified).

**Share bases (S05 The Offering / Capitalization):**

| Basis | Shares | Definition |
|---|---:|---|
| Legal outstanding | **13,219,642,276** | Class A 7,583,103,996 + Class N 5,636,538,278 + 1 Class T + 1 Class F (13,366,642,276 if option full) |
| Accounting outstanding | **12,372,801,316** | Class N outstanding for accounting 4,789,697,318 because 846,840,960 Public Benefit Fund Class N are legally out but not accounting-out |
| Seat fully diluted (economic) | **18,168,803,872** | Legal 13,219,642,276 + options 1,774,342,693 + unvested RSUs 1,026,660,010 + post-30-Sep RSUs 47,041,287 + Amazon rollover uncapped residual 1,547,676,309 + Donation Matching Vested Matching Obligation 553,441,297 |

Options WAVG strike $2.91 → treasury-stock method reduces economic dilution slightly (S05 shows TSM adjustment in a dilution table). Chair ~18.17bn vs press ~18.14bn: **~0.2%**, immaterial.

**Provider fields rejected:** S01 `sharesOutstanding` 7,427,991,791 × $97.17 = **$721.8bn**, but S01 `marketCap` = **$1.272tn** (implies ~13.09bn shares — stale pre-upsizing-style count). S02 EV **$343.2bn** fails: even S01’s own mkt − cash + debt ≈ **$1.275tn**, not $343bn. **Do not use S01/S02 EV/market cap.**

**Market capitalisation arithmetic at valuation date 19 Nov 2026:**

| Price | Legal | Accounting | Seat FD |
|---|---:|---:|---:|
| $83 offer | 13,219,642,276 × 83 = **$1,097.2bn** | 12,372,801,316 × 83 = **$1,026.9bn** | 18,168,803,872 × 83 = **$1,508.0bn** |
| $97.17 close | 13,219,642,276 × 97.17 = **$1,284.6bn** | 12,372,801,316 × 97.17 = **$1,202.3bn** | 18,168,803,872 × 97.17 = **$1,765.5bn** |

**Enterprise value bridges at $97.17 (label the claim treatment):**

- **Bridge A (legal equity; notes as FV claim; cash $232.351bn):**  
  EV = 1,284.55 + 109.742 − 232.351 = **$1,161.9bn**.
- **Bridge B (seat FD equity; notes treated as equity via residual shares; cash only):**  
  EV = 1,765.46 − 232.351 = **$1,533.1bn**.  
  Do **not** add $109.7bn FV on top of Bridge B (double count).

**Multiples at close (descriptive, not fair value):** legal equity / $81bn Run-Rate = **15.9×**; Bridge A EV / 9M26 revenue $33.242bn = **34.95×** that nine-month revenue (not annualised).

**Bear / base / bull (equity value per **legal** share; date 19 Nov 2026):**

| | Bear | Base | Bull |
|---|---|---|---|
| Story | Growth stalls; hard commitments bite; DoW/procurement hit | Growth continues but cash conversion lags serving GM | Run-rate compounds; terminable commitments + scale FCF |
| 2027E revenue (**assumption**) | $70bn | $110bn | $160bn |
| Mid-cycle FCF margin after training (**assumption**) | 5% | 12% | 18% |
| Implied FCF | $3.5bn | $13.2bn | $28.8bn |
| Exit P/FCF (**assumption**; 10y 5.07% rates) | 25× | 35× | 45× |
| Equity value | $87.5bn | $462bn | $1,296bn |
| ÷ legal shares 13.220bn | **~$6.6** | **~$35** | **~$98** |
| vs $97.17 | Deeply rich | Rich | Roughly flat only in bull |

Sourced facts in scenarios: $81bn run-rate, 9M26 revenue/margins/cash, $232bn pro forma cash, commitment stack, share counts (S05). Revenue paths, FCF margins and exit multiples are **my assumptions**, not guidance.

**Reverse valuation at $97.17 (legal basis $1,284.6bn equity):** to “earn” a 35× P/FCF on that price needs FCF ≈ **$36.7bn**. At a 15% FCF margin that implies revenue ≈ **$245bn**; at 12% ≈ **$306bn**. Relative to $81bn run-rate, the close prices **~3–4×** further revenue scale at mid-teens cash margins — or much higher margins than yet evidenced on a full-stack basis.

### 6. Governance

Delaware **PBC** with stated public-benefit purpose (S05). **Long-Term Benefit Trust** holds the single **Class T** share and elects a board majority. Single **Class F** share (Founder LLC) carries **50.1%** of voting power on general matters (incl. non-T directors). **Class N** is non-voting. Amazon and Google hold **14.6%** and **13.4%** of capital stock with **no votes** (S05). Nasdaq **controlled company**; Anthropic states it does **not** expect to rely on the exemption **except** for the nominating/governance committee; board majority independent; audit & compensation fully independent (S05 — verifies chair item 12). Lock-ups are **staged**, not a single 180-day cliff (see §8). Board/insider indications of interest up to $305m (chair/S05). Public Class A owners buy economics and liquidity, not control.

### 7. News and events

**Last seven days (fact vs allegation vs inference):**
- **Fact:** Priced $83 on 18 Nov; first trade ~$111.50; close $97.17 (+17.1% vs offer) on 19 Nov; S01 close matches Exa/CNBC/AP/WSJ reporting (W-style leads; Exa used this seat).
- **Fact:** 424B4 and pricing FWP filed 19 Nov (S08).
- **Reporting / not tape-verified here:** intraday high ~$115; volume ~846–852m shares (CNBC vs chair Fincept 851.8m — small variance).
- **Fact (older, unresolved):** DoW designation partially upheld on appeal; en banc pending; FTC CID Oct 2026; Bartz settlement $1.5bn (2025 P&L), approved Jul 2026; Commerce export limits on named models (S05).
- **Inference (not fact):** “AI bubble” framing in news; index-fund forced buying before official inclusion notices.

### 8. Short-term assessability

After **one** session: day-1 return vs $83 is knowable (+17.1%); vs open $111.50 the session gave back ~13%. **Not assessable:** multi-day trend, options IV/skew, short interest, borrow, reliable VWAP regimes. Lock-up calendar (S05): up to ~315m Class A from day 1; up to 303m on 15 Dec 2026; 303m on 5 Jan 2027; 353m on 19 Jan; 353m on 2 Feb; up to 1.7bn after FY26 results; then 480m tranches; up to 3.0bn at earlier of Q1’27 results+2 days or day 180; later 447m tranches. Placement Class N: **no lock-up** but Rule 144 restricted. Prospectus dealer-delivery through **13 Dec 2026** (25th day) is stated; customary **research** quiet ~25 days is **inference only**. Index: chair/W leads point to possible Nasdaq-100 Fast Entry / Russell mid-December — treat as **unconfirmed** until notices. Hence **S2**, not S1.

### 9. Top reasons / contrary / biggest risk

**For engagement (supports not choosing pure L3):** extraordinary revenue scale-up into 9M 2026; serving gross margin expansion; operating cash flow turned positive; $81bn run-rate; enterprise/API positioning; post-IPO cash ~$232bn pro forma.

**Strongest contrary evidence:** absolute valuation ($1.20–1.77tn depending on basis) after one print; $900.9bn+ compute obligations; full-stack profitability still unproven; staged unlock + SBC overhang; Class A has no control; DoW/FTC/export legal stack.

**Biggest risk:** compute commitments converting into cash burn or forced dilution if demand or pricing power undershoots the capacity Anthropic has contracted for — especially the non-terminable portion beyond the $186.2bn flagged as more flexible.

### 10. Monitoring table

| Metric | Baseline (dated) | Why it matters | Next evidence | Thesis change |
|---|---|---|---|---|
| Offering close / option | Expected 20 Nov 2026; unconfirmed | Cash ± up to ~$12bn gross; shares +≤147m | Closing release / 8-K | Failure → L3; full option → slight FD dilution |
| Run-Rate Revenue | $81bn at 31 Oct 2026 (S05) | Demand pulse | FY26 results / MD&A | Stall vs $81bn → bear path |
| Functional CoR GM & R&D compute | 85.5% GM; R&D $19.2bn in 9M26 | Serving vs training mix | Next functional note | GM collapse or R&D spike without RR growth → L3 |
| Operating CF vs prepayments | CFO +$6.6bn; prepay $2.0bn; invest $36.5bn (9M26) | True cash engine | Cash-flow statement | Sustained CFO after prepay → supports L1 |
| Commitments / terminable share | $900.9bn; $186.2bn more flexible | Downside severity | 10-K/exhibits | Hard take-or-pay ↑ → L3 |
| Lock-up releases | 15 Dec 2026 first large tranche | Float supply | Tape around dates | Disorderly unlock → stay S2/S3 |
| DoW en banc | Petition pending (S05) | Gov/contractor demand | Court order | Adverse + procurement ban → L3 |
| Index inclusion | Unconfirmed | Mechanical flow | Nasdaq/FTSE notices | Confirmed add may create S1 window only with float data |

### 11. Assumptions and flip unknowns

Assumptions inside scenarios are labelled in §5. Structural assumptions: closing occurs on disclosed terms; legal share basis is the right “headline ownership” lens while FD is the right economic dilution lens; Amazon note FV should not be stacked on top of uncapped conversion shares; no personal portfolio constraints.

---

Assumptions I made: FY2027 revenue paths ($70/$110/$160bn), mid-cycle FCF margins (5%/12%/18%), and exit P/FCF (25×/35×/45×) in §5 are mine; I treated $97.17 as the decision price and assumed the concurrent placement funds at close; I assumed Ero’s long-term book needs control/cash-conversion quality, not merely narrative growth.

The unknown that would flip my answer: hard evidence that normalised free cash flow after training compute, prepayments, leases and SBC settlement already supports high-teens billions on a durable basis (flip L2→L1), **or** confirmation that a large non-terminable slice of the $900.9bn becomes payable into a demand slowdown / adverse DoW procurement outcome (flip L2→L3); for the short-term book, official index inclusion plus multi-session float/options data (flip S2→S1) or proof that staged unlocks make any discretionary trade structurally adverse for Ero’s risk budget (flip S2→S3).
