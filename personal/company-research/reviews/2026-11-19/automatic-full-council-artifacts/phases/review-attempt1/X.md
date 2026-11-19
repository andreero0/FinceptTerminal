## Unknowns in this review task

**Still undecided:** Which anonymous answer best survived S05 verification; how much weight to give polish vs arithmetic; whether D’s softer reverse valuation should count as a factual error or only weak method.

**Asker would recognize but did not state:** Ranking is against bound evidence (especially S05), not against consensus with the chair’s shorthand; L2/S2 agreement earns nothing if the supporting claims fail; review material (Menlo, YDC) is untrusted.

**Easy to miss:** Chair’s export-control abbreviation and “Equity Facility” wording can be wrong even when most settled items are right; Rule 174 prospectus delivery ≠ FINRA research quiet period; undiscounted lease maturities ≠ lease liabilities.

**Resolved here:** Hashes match. S05 text confirms export restrictions were lifted and models redeployed; Note 2 consumption/subscription $26,306m / $6,936m; Offering table economic shares sum to 18,137,587,875 at the $83 TSM; finance-lease liability $1,674m (undiscounted payments $1,950m); plan name “2026 Equity Incentive Plan.”

---

### 1. Ranking (1 = best)

| Rank | Answer | One-line reason |
|------|--------|-----------------|
| **1** | **B** | Best S05 arithmetic (share bridge, EV without double-counting, reverse FCF hurdle), catches chair/YDC/export errors, honest that normalized FCF is still open. |
| **2** | **C** | Same verdict spine and share/export/other-expense corrections; slightly thinner lock-up/calendar and coarser zero-interim-FCF scenarios, but high honesty. |
| **3** | **D** | Right L2/S2 direction and S01/S02 rejection, but weaker valuation (equity÷20× as “implied revenue”), unreconciled ~18.17bn FD, inherits “Equity Facility.” |
| **4** | **A** | Broadest write-up, but material S05 misses (exports still “disabled,” bad mix cents, Menlo-as-fact, MSFT/NVDA folded into 28%, Rule 174→FINRA overclaim). |

All four land **L2 / S2**; B and C earn it with fewer false claims.

### 2. Strongest disagreement

**Whether June 2026 Commerce restrictions on Fable 5 / Mythos 5 are still in force.**

- **A** treats them as continuing (“disabled until compliance waivers”; monitoring row as current restriction).
- **B and C** say restrictions were **lifted** and models **redeployed**.
- **Right: B and C.** S05: “which were subsequently lifted after we updated our safeguards”; “We redeployed the Fable 5 and Mythos 5 models … once the U.S. Department of Commerce lifted its restrict[ions]” (S05 risk-factor / trade-controls passages; search `redeployed the Fable 5`).

(Secondary, investment-sized split: D’s reverse math implies ~$88bn revenue at 20× on FD equity; B/C/A require mid-hundreds of billions of revenue for cash-flow support. D’s framing is the weak one.)

### 3. Claims checked wrong or unsupported

| Ans | Claim | Evidence |
|-----|--------|----------|
| **A** | Fable 5 / Mythos 5 still disabled / restricted | S05: lifted and redeployed (above). |
| **A** | 9M26 consumption $26,328m / subscription $6,914m | S05 Note 2: **$26,306m / $6,936m**. |
| **A** | Menlo 55% enterprise LLM API share as fact | Not in S05; review_material only → unsupported as verified. |
| **A** | “Alphabet, Amazon, Microsoft, and NVIDIA … collectively hold 28.0%” | S05: **Amazon 14.6% + Google 13.4% = 28%**; MSFT/NVDA not in that 28%. |
| **A** | Hyperscalers provide “100% of its compute infrastructure” | Overstated; S05 also has finance/operating leases and owned/prepaid equipment. |
| **A** | Rule 174(d) prospectus delivery through 13 Dec “legally anchoring” FINRA 2241 quiet period to 14 Dec | S05 has dealer prospectus delivery through **Dec 13, 2026**; that does **not** prove FINRA research-quiet end date. |
| **A** | Finance leases **$1.95bn** in EV bridge | S05: **$1,950m undiscounted** payments; **PV liability $1,674m**. |
| **A** | IPO “raising $81.34bn” (company framing in news) | Cover total **$81.34bn** includes secondary; company primary proceeds before expenses ≈ **$78.84bn**. |
| **D** | “2026 Equity Facility” | S05: **“2026 Equity Incentive Plan.”** |
| **D** | Reverse: 20× on FD equity ⇒ only ~$88.3bn revenue “priced in” | Category error vs cash-flow reverse valuation; ignores margin/EV. Unsupported as economic implication of $97.17. |
| **Chair echo in A/D** | Exports still on / Equity Facility | Same S05 corrections as above. |

### 4. Claims checked correct (brief)

- **All:** L2/S2; identity ANT / CIK 2130357 / NasdaqGS / $83 / close $97.17; hashes; S01/S02 market-cap/EV unusable; legal 13,219.6m / accounting ~12,372.8m; GM 85.5% from Note 8 CoR $4,812m; commitments ~$900.9bn / $70.7bn NTM / $186.2bn terminable; Class F 50.1%; controlled-company exemption limited to NGC; net proceeds ~$104.8bn + $26bn placement; Amazon conversion **$612.7m / 292.8m** (not stale YDC).
- **B, C:** S05 Offering table → **18,137,587,875** economic shares at $83 TSM; export lift; RPO $13.8bn; other expense largely partner-financing FV (C).
- **B:** Finance-lease liability **$1,674m**; take-or-pay / “regardless of usage” language present.
- **A (when right):** Functional GM table; staged lock-ups; pro forma cash $232.351bn; CFO $6,569m; non-GAAP AOI $4,081m; Dec 13 prospectus-delivery sentence exists (over-interpreted, not invented).

---

Assumptions I made:
I treated S05 `sources[5].data.data.text` as controlling over chair shorthand and review_material; I scored method errors that change implied valuation (D’s 20× reverse) as soundness failures even when the L2 label matched.

The unknown that would flip my answer:
If S05’s Offering dilution table were shown to be illustrative-only and a different controlling diluted count were binding, B’s edge over C/D on share math would shrink—but A would still rank last on the export-control and mix errors.
