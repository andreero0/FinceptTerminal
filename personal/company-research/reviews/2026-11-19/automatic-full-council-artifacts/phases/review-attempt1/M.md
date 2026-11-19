## Unknowns in this review task

**Still undecided:** Whether ranking should penalize length, how much unverified DCF scaffolding counts versus S05 facts, and whether “research quiet period” claims count as verified when only Rule 174 dealer delivery is in the prospectus.

**The asker likely had in mind but did not state:** All four answers agree **L2 / S2**; differentiation is arithmetic (shares, EV, margins) and fabricated-or-sourced “facts,” not the verdict.

**Easy to miss:** The issuer’s **by-nature** “Compute and infrastructure” line ($18,808m in 9M26, S05 summary ops table) is not the same as functional cost of revenue; answers mix the two.

**Resolved here:** Checked disputes via read-only `python3 -I` slices of `Company-Evidence.json` → S05 (`sources[source_id=S05].data.data.text`), plus chair settled items in QUESTION.md.

---

## 1. Ranking (1 = best)

| Rank | Answer | One-line reason |
|------|--------|-----------------|
| **1** | **C** | Tightest S05 reconciliation (18.1376bn dilution bridge, $1.674bn finance leases, export “subsequently lifted,” governance nuance), labeled scenarios, honest S2—all with fewer hard errors than B. |
| **2** | **A** | Correct legal/accounting/FD share math, EV double-count rule, 85.5% functional GM, rejects S01/S02 cap fields, actionable L2 triggers; less filing line-work than C. |
| **3** | **D** | Accurate core filing numbers, good chair corrections (Equity Incentive Plan, export status), cautious manual scenarios; thinner on EV/lease detail than A/C. |
| **4** | **B** | Same L2/S2 but multiple presentation-as-fact errors (governance, Menlo 55%, token −60–80%, lease/debt adders, SBC) undermine chair-verifiable claims despite volume. |

---

## 2. Strongest disagreement

**Issue:** **B** states Anthropic “**elected to exempt itself**” from Nasdaq’s independent **nominating and corporate governance committee** requirement.

**Right:** **A, C, D** (and chair item 12): Anthropic qualifies as a controlled company but **“do not expect to rely on this exemption except** with respect to” the NGC, **which will not be entirely independent**—not a blanket opt-out.

**Evidence:** S05, Risk Factors / controlled-company disclosure (search: `expect to rely` + `nominating and corporate governance committee`).

---

## 3. Wrong or unsupported claims (checked)

| Ans | Claim | Evidence says | Source |
|-----|--------|---------------|--------|
| **B** | Elected full nominating-committee exemption | Partial reliance only; majority-independent board stated | S05, `expect to rely` |
| **B** | Menlo **55%** enterprise API share (fact) | Not in S05; YDC/review_material at best | S05 absent; review_material |
| **B** | Token pricing **−60–80%** y/y | No matching disclosure found | S05 search |
| **B** | **$1.95bn** finance leases in EV bridge | **$1,674m** total finance lease liabilities | S05, Note leases |
| **B** | FY2025 SBC **$1,158m** in ops exhibit | Personnel footnote: **$1.2bn** SBC | S05 summary ops (1) |
| **B** | **24%** of 9M26 run-rate international | Recognized int’l revenue **$9.772bn / $33.242bn ≈ 29%** | S05 Note 2 / segment |
| **B** | Statutory **2%** bar on PBC derivative suits (as stated) | `less than 2%` appears in filing but B’s legal framing oversimplifies | S05 (context not fully verified) |

---

## 4. Claims checked correct (brief)

- **All four:** L2 / S2; issuer **CIK 2130357**, **ANT**, **$97.17** close (S01); offer **$83** / **980m** shares; **L2/S2** appropriate after one session.
- **A, C, D:** Legal **13,219,642,276** shares; functional GM **85.5%** (9M26); **$900.9bn** commitments; reject S01 **$1.272tn** mkt cap / S02 **$343bn** EV.
- **C, D:** S05 dilution table sums to **~18.1376bn** at $83 TSM; **$612.7m / 292.8m** Amazon conversion (not stale YDC).
- **A:** Staged lock-up **303m** tranche **Dec 15, 2026** with **174m Class A + 129m Class N** caps matches prospectus table.
- **B (partial):** **43.4%** = \((33,242 − 18,808) / 33,242\) on nature “Compute and infrastructure” line—arithmetic correct, **label** contested vs functional **85.5%**.

---

Assumptions I made: Ranking weights correctness and S05 verifiability over completeness; unlabeled review_material stats count as unsupported; EV may omit small lease adjusters when clearly labeled.

The unknown that would flip my answer: Proof that **normalized free cash flow** (post-training, prepayments, leases, RSU cash) already runs at **high-teens billions** annually would shift the council toward **L1** and make **B**’s valuation-heavy approach relatively stronger; confirmation of **hard non-terminable** compute beyond the disclosed **$186.2bn** flex slice would strengthen **L3** and downgrade optimism in **C/D** scenarios.
