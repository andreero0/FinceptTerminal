### Stage 0: Unknowns Pass — ANT (Anthropic, PBC)

#### Errors and Misconceptions Caught in the Question Itself
1. **"Class N conversion" at IPO:** Class N does **not** convert at IPO. Preferred stock converted into Class A (4.41B) and Class N (4.15B); 313.3M Class N shares were sold in the concurrent placement. Class N is perpetual non-voting partner stock, converting to Class A only upon third-party transfer (*S05 search: "Class N common stock"*, p. 20, 25).
2. **Controlled-Company Status Reliance:** While qualifying via LTBT’s Class T share, S05 states Anthropic **does not expect to rely** on controlled-company exemptions, except for its Nominating Committee (*S05 search: "controlled company"*, p. 20, 114). Voting control over stockholder matters (50.1%) is held separately by Founder LLC via Class F stock.
3. **Department of War Litigation, Not Macro Trend:** The matter is active litigation (*Anthropic PBC v. Department of War*). N.D. Cal. granted summary judgment on First/Fifth Amendment and APA grounds (Aug 27, 2026), but a 2-1 D.C. Circuit panel upheld the Section 4713 supply-chain risk designation on Sep 25, 2026; en banc rehearing is pending (*S05 search: "Anthropic PBC v. Department of War"*, p. 341).
4. **Provider Data Discrepancies in S01/S02:** S01 reports `sharesOutstanding` of 7.428B with `marketCap` of $1.272T at $97.17 (7.428B × $97.17 = $721.8B). S01's cap prices total Class A + N shares (~13.09B), while its share count omits Class N. S02's `enterprise_value` of $343.2B contradicts actual net cash ($232.4B cash vs $109.7B debt).

---

#### 1. Known Unknowns (Undecided or Unresolved in Evidence)
1. **$900.9B Compute Commitments vs. Cash Flow:**
   - *Why it matters:* $70.7B due in 12 months and $451.6B by 2030 governs liquidity runway and dilution risk.
   - *Settling evidence & check:* S05 "Contractual Obligations" (*search: "$900.9 billion"*). *Checked:* Pro forma cash is $232.35B (p. 131; ~3.3-year runway); 9M-26 operating cash flow was $6.57B (p. F-12).
2. **D.C. Circuit En Banc Ruling in Department of War Lawsuit:**
   - *Why it matters:* Determines whether Anthropic and partners face federal contract bans under Section 4713.
   - *Settling evidence & check:* D.C. Circuit docket No. 26-5128 / S05 "Legal Proceedings" (*search: "Section 4713"*). *Checked:* En banc rehearing petition pending after 2-1 panel loss on Sep 25, 2026.
3. **Underwriters’ 147M Greenshoe & Secondary Liquidity:**
   - *Why it matters:* Adds 147M Class A shares ($12.04B cash), while missing borrow rates, options IV, and short interest leaves setups unassessable.
   - *Settling evidence & check:* Form 8-K / S05 "The Offering" (*search: "147,000,000"*) and S01 quote. *Checked:* Option unexercised at prospectus date; S01 provides only Day 1 close ($97.17).

---

#### 2. Unknown Knowns (Recognized by Asker but Unstated)
1. **Delaware PBC / LTBT Fiduciary Decoupling from Shareholder Value:**
   - *Why it matters:* Class T directors (elected by 5 independent trustees) must prioritize AI safety over equity profit, legally insulating the board from profit pressure.
   - *Settling evidence & check:* S05 "Our Governance Structure and Its Goals" (*search: "Long-Term Benefit Trust"*). *Checked:* LTBT holds 1 Class T share electing a board majority with zero economic rights.
2. **Amazon and Google Partner-Competitor Entanglement:**
   - *Why it matters:* Google and Amazon hold 31.5% and 34.4% of Class N stock (~13.4% and 14.6% total equity), provide compute, distribute Claude (79% consumption fees), yet market rival models.
   - *Settling evidence & check:* S05 "Concurrent Private Placement" and "Business" (*search: "Amazon.com, Inc."*). *Checked:* Google invested $10B Class N; Amazon holds 1.936B Class N shares.
3. **Initial Public Benefit Issuance & Strategic Lock-Up Exemption:**
   - *Why it matters:* 846.8M subsidiary Class N shares are excluded from GAAP (4.79B vs 5.64B issued), masking dilution; simultaneously, 313.3M placement shares bypass underwriter lock-ups.
   - *Settling evidence & check:* S05 Note 15 (*search: "Initial Public Benefit Issuance"*) and "Underwriting" (*search: "will not be subject to lock-up agreements"*). *Checked:* Excluded from GAAP and exempt from lock-up.

---

#### 3. Unknown Unknowns (Unconsidered Structural Dynamics)
1. **Founder LLC’s Class F 50.1% Voting Monopoly (Dual-Monarchy Structure):**
   - *Why it matters:* While LTBT controls the board, 1 Class F share gives co-founders 50.1% voting power over stockholder actions, disenfranchising public Class A shares.
   - *Settling evidence & check:* S05 "Description of Capital Stock—Class F Common Stock" (*search: "Founder LLC"*). *Checked:* Class F carries zero economic rights but 50.1% voting power.
2. **Donation Matching Plan Dilution (553.4M Shares + 1% Annual Evergreen):**
   - *Why it matters:* Drives dilution via 553,441,297 Class N shares for employee donations, plus an evergreen adding 1% annually through 2036.
   - *Settling evidence & check:* S05 Note 15 (*search: "Vested Matching Obligation"* and *"Donation Matching Plan"*). *Checked:* 553.4M shares reserved; 1% evergreen authorized.
3. **$109.742B Rollover Notes Overhang & Interest Subsidy Vulnerability:**
   - *Why it matters:* Retains $109.74B convertible debt (1.548B Class N shares), while $2.359B 9M-26 interest (S10A errored; S10B 1Y 4.62%) covers ~49% of Cost of Revenue ($4.812B), leaving margins vulnerable to rate cuts.
   - *Settling evidence & check:* S05 Capitalization Table p. 131 (*search: "Rollover notes"*), Statement of Operations (*search: "Interest income"*), and S10B. *Checked:* $109.742B notes remain pro forma; 9M-26 interest was $2.359B.

Assumptions I made: Pro forma net cash ($122.6B) and 9M-26 operating cash flow ($6.57B) cushion near-term compute obligations ($70.7B), while S01's $1.272T market cap reflects total economic equity (~13.09B shares) rather than the faulty provider share count.
The unknown that would flip my answer: An adverse en banc ruling upholding the Department of War's Section 4713 national security blacklisting, triggering mandatory supply-chain disengagement by defense contractors and cloud partners.
