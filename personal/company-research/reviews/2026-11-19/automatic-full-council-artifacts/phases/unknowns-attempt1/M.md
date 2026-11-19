## Stage 0 — Unknowns map (no verdict)

### 1. Known unknowns (still open in the evidence)

**Long-term bucket (L1/L2/L3)**  
- **Reverse valuation / intrinsic range:** No bear/base/bull or implied revenue–margin at $83 vs $97.17; `validated_calculations.withheld` = “Annual SEC group unavailable; no financial calculations performed.” **Settle:** deterministic valuation on S05 cash flows + explicit assumptions; or S05 “Summary consolidated financial data” + Capitalization + MD&A. **Checked:** S05 `Summary consolidated financial data` — 9M26 revenue $33,242M, net loss $(104,039)M; 2025 revenue $4,585M, net loss $(41,965)M.

**Short-term bucket (S1/S2/S3)**  
- **Assessable setup after one session:** No options chain, short interest, VWAP/base, or multi-day volume in archive; S01 is one regular close (2026-11-19 21:00 UTC, $97.17). **Settle:** exchange/OPRA data or S01 history after more sessions; S05 lock-up dates for float/supply. **Checked:** S05 `180-day` — complex lock-up/market standoff with early-release carve-outs.

**Market cap / EV at offer and close**  
- **Which share count prices trade on:** S01 `sharesOutstanding` 7,427,991,791 vs S05 offering 980M Class A and 9M26 basic/diluted WA ~1.82B (table truncated). Caps at $97.17 (~$1.27T per S01) vs S02 `enterprise_value` $343B on `market_cap` $1.27T — not reconciled. **Settle:** S05 Capitalization / “shares outstanding” / RSU settlement / concurrent Class N placement ($26B at $83). **Checked:** S05 `956,351,354`, `fully diluted`, `Pro forma as adjusted`.

**Listing identity**  
- S00 `listing_status` = `unverified` despite S01 quote. **Settle:** S05 cover + S08 `8-A12B`/`CERT` or Nasdaq symbol page. **Checked:** S05 `Nasdaq Global Select Market` / `ANT` / $83.00.

**Gross margin (functional COGS)**  
- S05 splits **Compute and infrastructure** as operating expense, not classic COGS; brief requires functional margin. **Settle:** S05 functional cost note + revenue recognition footnotes (`functional`, `cost of revenue`). **Checked:** `cost of revenue` and `Compute and infrastructure` in summary table; `Gross profit` rare (2 hits) — full bridge not extracted.

**Forward earnings power vs accounting losses**  
- 9M26 $(94,324)M “change in fair value of convertible notes, derivative liabilities, and SAFEs” vs $(1,260)M operating loss. L1/L3 turns on recurring economics vs mark-to-market. **Settle:** S05 notes on converts/SAFEs + post-IPO capitalization. **Checked:** summary operations table excerpt.

**Liquidity after IPO**  
- Pro forma cash, debt, converts, and net proceeds vs $900.9B+ commitments referenced in council memory/YDC (unverified). **Settle:** S05 Capitalization, debt footnotes, `non-cancelable`, `$900` / `900.9`. **Checked:** terms **FOUND** in S05 (not dollar-total slice read).

**Customer / partner concentration**  
- No S05 phrase `customer concentration`; many `Amazon` hits. **Settle:** S05 risk factors + revenue disaggregation. **Checked:** `customer concentration` **MISS**; `Amazon` 157 hits.

**Macro (rates)**  
- S10A fed funds **error**; only S10B Treasury (2026-11-18) and S10C CPI. **Settle:** S10A repair or FRED; tie to convert accounting and WACC assumptions.

**News (last 7 days)**  
- S07 headlines only (Google RSS); bodies not in package. IPO-day return/volume claims unverified. **Settle:** original articles (Bloomberg, etc.). **Checked:** S07 data[] present; Fincept `limitations` — headlines are leads.

**Peer valuation**  
- S11 lists 6 symbols (e.g. SHOP); fitness for frontier AI economics unsettled. **Settle:** explicit peer thesis + their filings, not provider defaults.

**Exhibits**  
- S05 `coverage_note`: linked exhibits are **separate documents**; full contract text may be absent. **Settle:** SEC exhibit pull for material purchase/compute agreements.

---

### 2. Unknown knowns (Ero would recognize but did not state)

- **Two portfolios, no weights:** Verdicts are qualitative; no “how much ANT.”  
- **Day-one IPO context:** First session (+17% vs $83); technicals and sentiment dominate S1/S2; L-options need multi-year evidence.  
- **Anthropic governance novelty:** PBC, LTBT, Class N, controlled company — L3 can be governance-driven even with growth. **Checked:** S05 `Long-Term Benefit Trust`, `controlled company`, `Class N`.  
- **Chair/seat conflicts:** Claude chairs; no Anthropic lab seat — grades, not advocacy.  
- **Provider noise on new tickers:** S03 annuals align with S05 revenue/loss magnitudes but may garble sub-lines; council must anchor on S05.  
- **Embedded YDC + prior Claude report:** Comparison only (`review_material.interpretation`); not proof. Task `170f289f`, tier deep.  
- **Ranking favors file-grounded claims:** Overstated precision on cap/EV without S05 capitalization is costly.

---

### 3. Unknown unknowns (not raised in the package)

- **Index inclusion / free-float definition** for multi-class + Class N strategic block — affects passive flows and S1 liquidity. **Settle:** index provider methodologies post-IPO, not in S05 alone.  
- **Regulatory step-change** (export controls, DoW/government AI procurement) after 2026-11-19 — **Checked:** S05 `Department of War` **FOUND**; forward rules are not in the archive.  
- **Strategic holder commercial terms** (Google/NVIDIA $10B Class N each at IPO price) — competition vs captive demand. **Settle:** S05 concurrent private placement + separate exhibit agreements.  
- **Model-capability shock** (rival release, pricing war) — not in filing window; matters for consumption vs subscription mix (S05 79%/21% in prior report — needs S05 re-citation in final seat).  
- **Energy/compute spot price spike** — could break unit economics despite commitments. **Settle:** forward energy/compute markets + S05 sensitivity disclosures.

---

### Resolved from evidence (how)

| Item | Finding | Hook |
|------|---------|------|
| IPO price / primary size | $83; company sells 956,351,354 Class A | S05 opening paragraphs |
| 9M26 scale | Revenue $33,242M; net loss $(104,039)M | S05 `Nine months ended September 30, 2026` |
| Close | $97.17 regular session 2026-11-19 21:00 UTC | S01 |
| EV inconsistency | MC ~$1.27T (S01/S02) vs EV $343B (S02) | S01/S02 fields |
| No native valuation guard | Calculations withheld | `validated_calculations` |
| Short-term data gap | One close; no derivatives | S01 + question §8 |

Assumptions I made: Stage 0 only — no L/S verdict; bounded S05 string search is incomplete footnote review; S07 titles treated as unverified leads.

The unknown that would flip my answer: *(N/A at Stage 0 — for the full council, the single flipper is likely reconciled **fully diluted / publicly tradable Class A share count** at the $97.17 close, which sets whether headline multiples imply hyper-growth or a provider artifact.)*
