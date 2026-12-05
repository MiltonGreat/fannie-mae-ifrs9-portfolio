# Fannie Mae IFRS 9 ECL Framework

**A mortgage ECL stress-testing framework — and a case study in knowing what not to claim.**

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![IFRS 9](https://img.shields.io/badge/IFRS%209-Methodology%20Demo-orange)
![OSFI E-23](https://img.shields.io/badge/OSFI%20E--23-Aligned-lightgrey)
![SR 11-7](https://img.shields.io/badge/SR%2011--7-Partially%20Aligned-yellow)
![Status](https://img.shields.io/badge/Status-Portfolio%20Artifact-lightgrey)

---

## The business problem

A bank's finance and risk teams must estimate Expected Credit Losses (ECL) under IFRS 9 — a forward-looking, probability-weighted estimate of losses on the loan book, updated every reporting period. The estimate drives provisioning, capital planning, and stress testing.

The framework has three hard parts:

1. **PD, LGD, and EAD must be estimated** — not from historical averages, but from a model that responds to economic conditions.
2. **Loans must be sorted into three stages** (performing, significant increase in credit risk, credit-impaired), each with a different ECL basis.
3. **The result must be probability-weighted across scenarios** — baseline, adverse, severely adverse, and tail — and discounted to present value.

This project demonstrates all three on public Fannie Mae data, with every methodological decision documented. **What it does not do is calibrate PD, LGD, or EAD to a real bank's portfolio** — those are assumption-based, and the project is transparent about which assumption each number rests on.

**The framing discipline is the point.** An earlier version of this project characterized its capital result as "Inadequate under stress." That was wrong — the ratio was a scale mismatch, not a capital adequacy finding. Correcting that framing is the most valuable thing this project demonstrates about model governance.

---

## What the pipeline reports

The six-notebook pipeline is the repository's current content. Every number below is from that pipeline's committed outputs.

| Metric | Value | What it means |
|---|---|---|
| Portfolio size | 100,000 rows | Random sample (seed 42) from the Fannie Mae tape |
| Default rate (observed) | 0.94–0.95% | Backward-looking frequency in the sample; a loan-month delinquency rate, not a lifetime default rate (see "What this does not demonstrate") |
| PD (calibrated, unconditional) | 0.95% | Sample default rate; clipped to floor 0.01%, cap 20% |
| Average LGD | 44.29% | Base 45% + age/LTV/property adjustments — inside the 40–60% benchmark band |
| Average EAD (per loan) | ~$204,745 | After prepayment (8%) and curtailment (2%) adjustments. EAD ratio 86.95%, above the 50–85% target band — flagged as AP-03 |
| Probability-weighted ECL (per loan) | ~$2,231 | Across four scenarios (45/30/15/10 weights) |
| Portfolio ECL (weighted) | ~$223M | Per-loan ECL × 100,000 |
| ECL / total assets (coverage diagnostic) | 22.3% | A coverage metric, not a capital-adequacy finding — see "The framing correction" |

> **Note on the EAD ratio.** The EAD ratio of 86.95% is above the 50–85% target band. This triggers investigation trigger IT-03 and appears as Finding FM-R-08 in the remediation register. It is not necessarily a methodology error — a portfolio weighted toward younger loans (before prepayment and curtailment have had time to reduce the balance) will naturally show a higher ratio. It is disclosed and flagged, not suppressed.

> **Note on the severity check.** The Severely Adverse scenario's ECL rate is 1.27× the 2008–2010 historical average, below the 1.5× target in the Decision Criteria Register. The notebook logs an AP-05 warning and an IT-05 investigation trigger. The correct reading is: the assumed scenario multipliers produce a scenario the register considers *insufficiently severe*, not that the portfolio is safe. This is documented as Limitation L9.

---

## The six notebooks

The pipeline runs in order. Each notebook consumes the preceding one's outputs and asserts the presence of upstream contracts at start; a missing upstream file halts the notebook with a `FileNotFoundError` rather than silently falling back to defaults.

| # | Notebook | Focus | Key outputs |
|---|---|---|---|
| 01 | `01_Data_Loading_&_Cleaning` | Load, sample, clean | Clean frame, missing indicators, assumptions register, `data_quality_summary.json` |
| 02 | `02_eda_and_risk_factor_analysis` | Risk factor analysis | Risk drivers, correlations, vintage patterns, t-test results |
| 03 | `03_ifrs9_pd_lgd_ead_calibration` | PD/LGD/EAD calibration | IFRS 9 parameters, stage classification, ECL per stage and scenario, `notebook_03_parameters.json` |
| 04 | `04_stress_testing_and_scenario_analysis` | Scenarios and coverage | Scenario ECLs, PD-cap sensitivity, severity check, coverage diagnostic, fairness assessment |
| 05 | `05_compliance_reporting_and_dashboard` | Reporting | Compliance report with `[ANALYST: …]` placeholders, decision log, manifest |
| 06 | `06_Export_Your_Data_for_Power_BI` | Data export | Fact and dimension tables, data dictionary, manifest |

See `notebooks/README.md` for run order, per-notebook failure modes, and what each consumes and produces.

---

## The reconciliation audit

**The six-notebook pipeline has been audited against a specification set, and the audit found divergences.** The audit is documented in `governance/reconciliation-record.md` (A09). It is the repository's most consequential governance artifact, and the one to read if you want to understand what the pipeline actually does versus what it was specified to do.

The audit found divergences of three kinds:

| Resolution type | What it means | Example |
|---|---|---|
| **CODE** | The spec was right; the code was fixed | The PD construction's `max()` normalizer made PD a function of the sample. A fixed-domain construction was specified; a successor notebook (reconciled NB01) implements it. The six-notebook pipeline still contains the original. |
| **SPEC** | The code was right; the spec was fixed with rationale | A single 20% missingness threshold conflicted with the pipeline's 50% drop rule. Resolved as a two-tier rule (>20% investigate, >50% drop) in A03. |
| **RECORD** | The divergence is accepted and disclosed; no fix | AP-02 fires (or would fire) at the measured LGD. The threshold stands; the failure is recorded. |

**The reconciled successors to NB01 and NB02 exist, but they are not in this repository.** They live in the reconciliation record's row references and in a separate case study. The six-notebook pipeline is what the repository carries; the reconciled pair is what the audit produced. A reader who wants the reconciled state should read A09, not expect the notebooks here to reflect it.

**What this means for the numbers in this README.** The 44.29% LGD, the 1.27× severity, and the 86.95% EAD ratio are the six-notebook pipeline's numbers. The audit found that some of these do not survive the reconciliation: the LGD construction that produces 44.29% is not the construction A05 specifies, and the 1.27× severity is not the comparison A07's AP-05 names. Both are documented in A09 as divergences (D-07 and D-15). The numbers here are reported as the six-notebook pipeline produced them, and A09 records what the audit found.

---

## IFRS 9 parameters

| Parameter | Value | Description |
|---|---|---|
| Default rate (observed) | 0.94–0.95% | Backward-looking frequency in sample |
| PD (unconditional) | 0.95% | Forward-looking estimate; floor 0.01%, cap 20% |
| Average LGD | 44.28% | Base 45% + collateral adjustments; floor 10%, cap 90% |
| Average EAD | ~$204,745 | After prepayment (8%) and curtailment (2%) adjustments |
| EAD ratio (EAD / ORG_UPB) | 86.95% | Above 50–85% target band; flagged as AP-03 |
| ECL (unstressed, per loan) | ~$835 | PD × LGD × EAD × discount factor |
| Probability-weighted ECL (per loan) | ~$2,231 | Across four scenarios |
| Discount factor | 1 / (1 + 0.035) | EIR = 3.5% (industry average) |

### IFRS 9 stage distribution

| Stage | Share | ECL basis |
|---|---|---|
| Stage 1 | ~89.1% | 12-month ECL |
| Stage 2 | ~9.9% | Lifetime ECL (proxy SICR) |
| Stage 3 | ~1.0% | Lifetime ECL (credit-impaired) |

**Stage 2 is SICR-by-construction, not observed credit deterioration.** The Stage 2 population is the highest-risk decile of non-defaulted loans by `pd_estimate`. This produces a Stage 2 fraction of ~9.9% by construction. The mechanism is disclosed in the notebook's output. Documented as Finding F-07 and Limitation L2.

**What a true SICR assessment would require.** IFRS 9 §5.5.9 requires assessing whether credit risk has *increased significantly since initial recognition*, using all reasonable and supportable information available without undue cost or effort. This dataset contains origination characteristics and a default outcome; it does not contain current credit scores, current delinquency status, or any observation of the borrower's circumstances at the reporting date. A true SICR assessment cannot be made with origination-only data. The proxy is a cross-sectional risk ranking, not a change-since-origination assessment.

**What a true 30-DPD backstop would require.** IFRS 9 §5.5.11 creates a *rebuttable* presumption that 30 days past due is a SICR trigger — not an automatic rule. The notebook applies the backstop without rebuttal, which is conservative but is a simplification, not a standard-compliant implementation.

---

## Scenario analysis

| Scenario | PD | LGD | ECL (per loan) | Weight | Weighted ECL |
|---|---|---|---|---|---|
| Baseline | 0.95% | 44.28% | ~$835 | 45% | ~$376 |
| Adverse | 1.72% | 53.13% | ~$1,803 | 30% | ~$541 |
| Severely Adverse | 2.86% | 66.41% | ~$3,756 | 15% | ~$563 |
| Tail Risk | 4.29% (capped) | 88.55% | ~$7,512 | 10% | ~$751 |

**Probability-weighted ECL (per loan): ~$2,231.**

### What the scenario design does and does not do

The scenario design has two layers that are not connected:

- **Layer 1 — macro narratives** (GDP, unemployment, HPI). Documented for context, **not used in the calculation**.
- **Layer 2 — PD/LGD multipliers.** Direct inputs to the ECL arithmetic.

IFRS 9 §5.5.18 requires incorporating forecasts of future economic conditions. Here, the economic conditions are narrated but not modelled. Changing the macro dict changes nothing. **This is a methodology demonstration of the arithmetic of probability-weighted ECL, not an implementation of the economic linkage that §5.5.18 requires.**

### PD cap sensitivity

The Tail Risk scenario's PD is capped at 20% (the config's `pd_cap`). In this run, the cap **does not bind** — Tail Risk PD (4.29%) is below the cap, so the cap-sensitivity effect is +0.0%. The mechanism is documented as Limitation L6.

### Severity calibration check

The Severely Adverse ECL as a rate of EAD is compared against the 2008–2010 historical average (1.44%). The pipeline reports a ratio of **1.27×** historical — **below** the 1.5× threshold in the Register. This triggers IT-05. It is a directional check, not a reproduction of the 2008 crisis. And the comparison is **circular in a specific way** the disclaimer names: the Severely Adverse ECL is produced by the 3.0× PD multiplier, so the check tests whether the multiplier produces a result above the target, not whether the multiplier is right.

### The 3.0× multiplier

The Severely Adverse PD multiplier (3.0×) and LGD multiplier (1.5×) are **assumptions with a precedent label** — "the 2008 financial crisis" — not calibrated parameters. A validator should ask: what evidence supports 3.0× rather than 2.0× or 4.0×? The notebook's answer is the precedent, not a derivation.

---

## Fairness testing

| Assessment | Status |
|---|---|
| Fair lending testing | **Not performed** |
| Reason | Dataset contains no protected-class attributes or usable geographic proxies |
| Attributes checked | race, ethnicity, sex, gender, marital status, national origin, religion, age band, state, region, census tract, ZIP, MSA |
| Attributes found | None usable as protected-class proxies |

**What this means.** Fair lending testing under ECOA (US), OSFI E-23 s.6.0 (Canada), and equivalent regimes requires testing on protected classes. The Fannie Mae public dataset does not contain them, and fair lending compliance **cannot be verified from this data**.

The pipeline **does** run fairness testing on the geographic proxies it has — state, MSA, ZIP — and reports the results with an explicit `UNRELIABLE` flag, because the 4/5ths rule at cardinality 52 / 328 / 638 produces degenerate results (many groups with zero defaults → DI = 0.00%, which is not evidence of discrimination). Documented as Finding FM-R-09 and Limitation F-L2.

**What "UNRELIABLE" means, and why it is not "Non-Compliant."** The 4/5ths rule is a disparate-impact test designed for binary or low-cardinality protected attributes. Applied to geographic splits with hundreds of groups, the test is being used outside its intended scope. `UNRELIABLE` means *the test cannot tell you*; `Non-Compliant` would mean *the test was performed and failed*. The notebook never writes the latter. The analyst, writing the Validation Opinion, can honestly write "Not Assessed" rather than "Non-Compliant."

**Proxy risk that is not tested.** A variable correlated with default may be a proxy for something else — `NUM_BOR` (number of borrowers), for example, is plausibly a proxy for household structure. A model that uses `NUM_BOR` may pick up a protected-class-correlated signal even when the variable itself is facially neutral. NB02 surfaces this question; the pipeline does not resolve it. **This is the deeper fair-lending exposure the pipeline does not test.**

---

## Regulatory posture

Each framework is assessed against what the project **actually demonstrates**, not what it would require in production.

| Regulation | Status | Notes |
|---|---|---|
| **IFRS 9** | Methodology demonstration only | ECL measurement, three-stage classification, and probability weighting implemented. SICR uses a proxy (top-decile, not true SICR). Not suitable for provisioning without recalibration. |
| **OSFI E-23** | Aligned with limitations | Data quality and documentation practices followed. Fair-lending testing not performed. Not validated for Canadian portfolios. |
| **SR 11-7** | Partially aligned | Model documentation and outcomes analysis implemented. **Independent validation was not performed** — the pipeline is a first-line methodology demonstration, not a second-line validation. |
| **ECOA** | Not assessed | Dataset lacks protected-class attributes. |
| **Basel III** | Framework reference only | Capital framework concepts (CET1, RWA) are referenced but the pipeline does not implement a capital adequacy calculation. Coverage diagnostic only. |

**On "aligned" vs "compliant."** The README uses "aligned" rather than "compliant." "Compliant with limitations" is a status an institution writes in a Validation Opinion, against its own regulatory obligations. A demonstration project cannot award itself that status.

---

## The claim-authorization discipline

Every notebook in this pipeline deliberately stops short of writing a compliance verdict. The claim-authorization discipline is enforced in code:

- **NB03** declares its scope in code comments and prints. The word "Compliant" is not used.
- **NB04** asserts that no fairness result contains a `PASS` token, and that high-cardinality results are flagged `UNRELIABLE`.
- **NB05** asserts that the executive summary is a placeholder and that the report contains no `Compliant`, `Non-Compliant`, `PASS`, `FAIL`, `Adequate`, `Inadequate`, or `Validated` tokens. The self-check message announces "completed," not "PASS."
- **NB05** verifies that every artifact cited in the compliance table exists before the report is written.
- **NB06** asserts that no ROC/AUC function is in the namespace (C5 scope guard).

**Why this matters.** The pipeline produces **evidence**, not **verdicts**. Every compliance status in the report is an `[ANALYST: insert status]` placeholder. The analyst writes the verdict; the notebook supplies the evidence.

---

## On the absence of a Validation Opinion

**No Validation Opinion exists for this project.** The Lending Club project (the companion repo) has a Validation Report because it is a *validated model*. The Fannie Mae project is a *framework* — a methodology demonstration, not a production model. A framework that has not been independently validated should not have a Validation Opinion claiming it has. The framework's deliverables document what the pipeline computes and what it does not.

---

## Technical stack

- **Language:** Python 3.10+
- **Core:** pandas, numpy, scipy, scikit-learn
- **Visualization:** matplotlib, seaborn
- **Governance artifacts:** JSON and CSV, each carrying `run_id` and `notebook_version`
- **Power BI exports:** fact and dimension tables, data dictionary, manifest

### Reproducibility

Every notebook run produces an audit log, a `run_id` on every artifact, and a SHA-256-16 hash on every saved file. The same random seed (42) is used throughout. `run/verify.py` checks the committed artifacts' hashes against `run_manifest.md`.

---

## Key documents

| Document | Description |
|---|---|
| `outputs/reports/ifrs9_compliance_report_v1_2.txt` | Compliance report with analyst placeholders |
| `outputs/reports/pd_lgd_ead_calibration_summary_v1_2.txt` | PD/LGD/EAD calibration results |
| `outputs/reports/decision_log_v1_2.txt` | 25 decisions with rationale |
| `outputs/reports/notebook_03_parameters.json` | Calibration contract for downstream notebooks |
| `outputs/notebook_04_results.json` | Stress-testing and fairness results |
| `powerbi_exports/data_dictionary.md` | Column-level documentation with limitations embedded |
| `governance/reconciliation-record.md` | A09 — the audit of NB01/NB02 against the specification set |

---

## Related repositories

- [model-analysis-package](https://github.com/MiltonGreat/model-analysis-package) — the MAP anchor: the governance framework and package deliverables
- [lending-club-model-validation](https://github.com/MiltonGreat/credit-lending-club-validation) — the companion independent validation

## License

MIT
