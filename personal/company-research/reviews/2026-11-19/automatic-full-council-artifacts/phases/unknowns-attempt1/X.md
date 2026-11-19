## Stage 0 — Unknowns only (no verdict)

Bound hashes checked: `RESEARCH-BRIEF.txt` = `8e60dff7…7fd2`; export `Company-Evidence.json` = `ea46ee13…0138`. S05 `complete: true`, 1,608,863 chars. Tools this pass: local `python3 -I` extracts only (no paid synthesis, no live web).

---

### 1. Known unknowns (undecided / unresolved in the package)

1. **Post-IPO enterprise value at the $97.17 close.** S01/S02 market cap ≈ $1.27T; S02 EV ≈ $343B is arithmetically inconsistent with S02 cash/debt (implied EV ≈ mcap − cash + debt ≈ $1.27T). **Matters:** L1 vs L3 and reverse valuation. **Settle with:** rebuild from S05 capitalization + as-adjusted cash/debt/notes; discard S02 EV until reconciled. *Checked:* S02 fields; S05 “net proceeds” (~$104.8B / $117.0B with greenshoe).

2. **Which share base is “the” equity: Class A only vs Class A+N (and converts).** S05 post-deal ~6.63B Class A + ~5.32B Class N; S01 `sharesOutstanding` ≈ 7.43B. **Matters:** every $/share and market-cap claim. **Settle with:** S05 “Capitalization” / “Description of Capital Stock”; state A-only vs A+N explicitly.

3. **Gross margin from functional cost of revenue.** S05 states 2025 reclass *away* from functional CoR/gross profit to nature-of-expense; S03 still shows CoR. **Matters:** required financials section and pricing-power read. **Settle with:** S05 MD&A search “functional classification” + any still-disclosed CoR bridge; else label incomplete.

4. **Amazon Notes residual after ownership-cap conversion.** S05: cap not waived; leftover converts later. **Matters:** dilution, debt vs equity in EV, controlled-company path. **Settle with:** S05 “Amazon Notes” / ownership-cap passages + post-IPO 8-K when filed (S09 currently empty).

5. **Greenshoe exercise and day-1 float.** Option exists; exercise unknown after one session. **Matters:** S1 vs S2, primary share count, net cash. **Settle with:** underwriter notice / pricing FWP follow-ups (S08 URL only; body not archived).

6. **Short-term trading inputs after one session.** No options chain, short interest, multi-day returns, or index-inclusion calendar in archive; S05 has no “quiet period” / “short interest” / “S&P 500” / “Russell” hits. **Matters:** forces S2 vs S1/S3 until those exist. **Settle with:** exchange/vendor tape + FINRA short interest + Nasdaq quiet-period practice.

7. **Fed-funds path (S10A `error`).** Curve (S10B) and CPI (S10C) present; policy rate missing. **Matters:** discount-rate / liquidity macro channel. **Settle with:** FOMC/fed-funds series for 2026-10-05→11-19.

8. **Exhibits and 9 of 32 filings.** S05 note: exhibits separate; S00 23/32 returned. Lease/purchase detail beyond the ~$900.9B aggregate may sit in exhibits. **Matters:** liquidity/commitment risk for L2/L3. **Settle with:** retrieve cited exhibits + missing inventory items.

9. **News bodies unverified.** S07 = headlines only. **Matters:** 7-day event section. **Settle with:** original pages for each material S07 URL (W01+).

10. **Portfolio constraints.** Brief/question: no sizes, horizons, or risk budgets. **Matters:** allocation stays unassessed; L/S choice is directional only. **Settle with:** user portfolio inputs (outside evidenceContinuing the Stage 0 unknowns list from the cut-off.

---

### 1. Known unknowns (continued)

10. **Portfolio constraints.** Brief/question: no sizes, horizons, or risk budgets. **Matters:** allocation stays unassessed; L/S choice is directional only. **Settle with:** user portfolio inputs (outside this package by design).

11. **Peer set for valuation.** S11 peers are SHOP/CRM/UBER/ADP/SNOW/NOW — application-software names, not frontier-lab comps. **Matters:** relative multiples and “cheap/expensive” language. **Settle with:** disclose S11 as discovery-only; build AI-infra/lab comps from original filings/quotes (live tools later), or withhold peer EV/sales conclusions.

12. **Validated SEC financial arithmetic withheld.** `validated_calculations.values` empty; withheld: “Annual SEC group unavailable.” S03 annuals exist and match S05 revenue ($386M 2024, $4,585M 2025), but 9M’26 is S05-only. **Matters:** any seat that leans on archive “validated” ratios is on sand. **Settle with:** hand-reconcile S05 statements for YE24, YE25, 9M’26 separately.

---

### 2. Unknown knowns (asker would recognize; not written down)

1. **One regular session is not a tradable history.** First day (S01 close $97.17 at 2026-11-19 21:00 UTC) cannot support durable technicals, vol regimes, or event studies. **Matters:** short-term default is structurally S2 unless a defined catalyst setup is proven. **Settle with:** multi-session tape + stated setup rules.

2. **S00 `listing_status: unverified` vs live quote.** Formal SEC extractor lag; S01/S05 already show NasdaqGS “ANT” and trading. **Matters:** identity section must reconcile, not treat S00 as “not listed.” **Settle with:** S05 cover (“approved to list… ANT”) + S01 quote + CERT/8-A12B in S08 inventory.

3. **Provider overview fields are not prospectus GAAP.** S02 `total_revenue` ≈ $35.3B clashes with S03/S05 YE25 $4.585B and sits near 9M’26 $33.242B — period/concept muddle. **Matters:** false “run-rate” if S02 is used raw. **Settle with:** S05 “Revenue $… Nine Months Ended September 30, 2026”; ignore S02 revenue for historical tables.

4. **PBC / LTBT / controlled-company stack is the governance thesis, not a footnote.** Cover + governance sections state PBC, LTBT, Class T/F, controlled company. **Matters:** can alone justify L3/L2 for some investors even if growth is strong. **Settle with:** S05 “Our Governance Structure,” “controlled company,” “Long-Term Benefit Trust.”

5. **~$900.9B compute/lease commitments dominate the balance-sheet story.** Already in S05 near “purchase commitments.” **Matters:** IPO cash (~$105B net) does not “cover” the commitment stack on a naive reading. **Matters for L2 wait-levels:** delivery schedules, cancellation rights, take-or-pay. **Settle with:** S05 commitments note + exhibits.

6. **Consumption vs subscription mix is disclosed.** ~79% consumption / ~21% subscription for 9M’26 (S05). **Matters:** pricing power and cyclicality of “AI demand.” Already checkable; seats should not treat mix as unknown.

7. **Chair/issuer conflict and empty Anthropic seats** are process facts in QUESTION.md, not investment evidence. **Matters:** ranking hygiene only.

8. **Question’s “Department of War” language is in the prospectus, not asker invention.** S05 hit: early-2026 DoW / Defense Production Act suggestion re autonomous-weapons limits. **Matters:** treat as disclosed political/regulatory risk, not a garbled prompt.

---

### 3. Unknown unknowns (little or nobody has raised)

1. **When/how remaining Amazon Notes convert post-cap — and whether that prints as a surprise supply event.** Residual conversion mechanics after IPO day are easy to miss beside the big primary deal. **Matters:** delayed dilution and overhang for both L and S. **Settle with:** S05 Amazon Notes + first post-IPO ownership/8-K.

2. **Class N concurrent private placement liquidity / leak-into-float path.** S05: Class N concurrent shares are *not* underwriter lock-up; restricted under Securities Act only. **Matters:** effective free float and “lock-up calendar” narratives that only track Class A. **Settle with:** S05 “Concurrent Private Placement” + Rule 144 timeline.

3. **Nature-of-expense reporting may permanently block clean gross-margin history.** If functional CoR never returns in 10-Ks, the brief’s required “gross margin from functional CoR” stays structurally incomplete. **Settle with:** future periodic filings (none yet; S04/S06 N/A).

4. **Export-control / chip-supply second-order effects on the $900.9B stack.** S05 mentions export controls; linkage to commitment renegotiation is not quantified. **Matters:** bear case on margin and growth. **Settle with:** S05 export-control risk + supplier contract terms in exhibits / later 8-Ks.

5. **Energy / power-availability as a hard capacity constraint** (terms present in S05) vs pure “GPU spend” framing. **Matters:** whether revenue can keep compounding at 9M’26 pace. **Settle with:** S05 energy/data-center passages + utility/counterparty disclosures.

6. **Index-inclusion and passive flow timing** absent from S05/S07. **Matters:** multi-week S-portfolio flows after IPO seasoning. **Settle with:** S&P/Nasdaq/Russell methodology calendars (external).

7. **Quiet-period / initiation-wave date** not in S05 text search. **Matters:** classic post-IPO S1 setups often hinge on bank initiations. **Settle with:** underwriting docs / bank policy + first initiation cluster (external).

8. **Whether day-1 $97.17 already embeds a “winner” narrative that later 10-Q deceleration would break harder than private-market holders expect.** Not measurable from one print. **Settle with:** next quarterly S05-comparable disclosure vs 9M’26 $33.242B run-rate.

---

### Errors / traps in the question or package (flagged for the chair)

- Asking for functional gross margin while S05 documents abandonment of that presentation.
- Treating S02 EV / S02 revenue as usable without reconciliation (EV field fails arithmetic guard).
- S10A error and exhibit gap mean macro policy rate and some commitment detail are **not verified**, not “zero.”
- S07 headlines ≠ verified news facts.
- “Listing unverified” (S00) must not override S01+S05 trading/listing evidence.

---

Assumptions I made: Stage 0 only — S05 text searches and S00–S11 metadata are enough to classify unknowns; I did not re-read every footnote or any exhibit; YDC/`review_material` were not treated as sources.

The unknown that would flip my answer: a reconciled post-IPO fully diluted share count plus as-adjusted net cash/debt (and Amazon Notes residual) that either validates ~$1.3T economic equity value or shows the true EV/share picture is radically different from the S01 print.
