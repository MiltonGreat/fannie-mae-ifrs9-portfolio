# Fannie Mae IFRS 9 ECL Framework

**A mortgage ECL computation — and a case study in what a specification set catches when it is checked against the code that implements it.**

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

This project demonstrates all three on public Fannie Mae data, with every methodological decision documented and every number traceable to a specified parameter. **What it does not do is calibrate PD, LGD, or EAD to a real bank's portfolio** — those are assumption-based, and the project is transparent about which assumption each number rests on.

**The reconciliation is the point.** The project's distinguishing feature is not that it computes an ECL figure — it's that a specification set (A01–A09) was written against the code and the code was audited against it. The audit found divergences. Some were fixed in code; some were fixed in the specs; some remain open and are recorded as open. The register that records this (`A09 FM-REC-001`, version `1.1.0-post-reconciliation`) is the artifact that makes the project checkable, and it is the one to read first if you want to understand what the pipeline actually does versus what it was specified to do.

---

## What the pipeline reports (current run)

Every number below is from the reconciled pipeline: NB01 run `20261202_153118` → clean frame hash `c0b5546e5bbd8a73`, shape `100,000 × 179`; NB02 run `20261203_125831` → `outputs/reports/ecl_results.json`.

| Metric | Value | Source | Reading |
|---|---|---|---|
| Portfolio size | 100,000 rows | NB01 | **Not 100,000 loans** — 65,057 unique IDs (L11 confirmed open; see below) |
| Default rate (`default`, per-row) | 0.94% | NB01 | A loan-month delinquency rate, not a lifetime default rate (L12 closed; see below) |
| PD (`pd_estimate`, mean) | 3.54% | NB01 | Fixed-domain construction (D-01/D-02); floor 0.01, cap 0.20 |
| LGD (`lgd_final`, mean) | 13.16% | NB01 | Constructed as a function of PD; **outside the 40–60% benchmark and outside the 30–70% fail band** → AP-02 FAILED |
| EAD (`ead_final`, mean) | $205,578 | NB02 | Prepayment × curtailment applied to winsorized `ORG_UPB` |
| EAD / UPB ratio | 87.10% | NB02 | **Above the 50–85% fail band** → AP-03 FAILED |
| Unconditional ECL (total) | $93.75M | NB02 | PD × LGD × EAD × discount factor; **not the reported ECL** |
| Probability-weighted ECL (total) | $266.86M | NB02 | Four scenarios, 45/30/15/10; the reported figure |
| ECL / EAD | 1.30% | NB02 | Within the 1–3% target band → AP-04 PASS |
| ECL / UPB | 1.13% | NB02 | Reported for completeness; not a guard criterion |
| Severity (SA / Baseline, within-run) | 4.04× | NB02 | **Not the criterion AP-05 names** (2008–2010 historical comparison is unavailable) → AP-05 NOT_ASSESSED |

### Guard verdicts

The Decision Criteria Register (A07) pre-registers four guards, and NB02 fires all four against the frozen thresholds:

| Guard | Verdict | Value | Why |
|---|---|---|---|
| AP-02 (LGD benchmark) | **FAILED** | 13.16% | Outside the 30–70% fail band. The constructed LGD is well below the empirical loss-severity benchmark because it is a function of PD, which is low on this portfolio. The threshold is not changed. |
| AP-03 (EAD / UPB ratio) | **FAILED** | 87.10% | Above the 50–85% fail band. The portfolio is young (AGE 7–31 months), so prepayment and curtailment have had little time to reduce balances. A disclosed consequence of applying long-horizon factors to a young book (L9 / A07 §3). |
| AP-04 (ECL / EAD ratio) | **PASS** | 1.30% | Within the 1–3% target band. |
| AP-05 (Scenario severity) | **NOT_ASSESSED** | 4.04× (within-run) | The 2008–2010 historical comparison the criterion names is unavailable in this dataset (L9). The within-run SA/Base ratio is recorded for transparency but does not answer AP-05. Reporting PASS or FAILED on a different ratio would misrepresent the criterion's status. |

**Why the failures are reported, not suppressed.** A07 §2's anti-gaming rule forbids changing a threshold to make a run pass. A guard whose threshold is wrong is a version-bumped register change, not a code patch. AP-02 and AP-03 fire on this run; they are recorded, and A09 D-07 (AP-02) and D-15 (AP-05) carry them as open or recorded states. That is the register working, not the pipeline failing.

---

## The two limitations the reconciliation settled

The pipeline's two most consequential data limitations were not resolved before the reconciliation; they were **recorded and carried forward**, then resolved (or confirmed open) by NB01's checks. The current status is:

**L11 — Unit of analysis: CONFIRMED OPEN.** The Fannie Mae tape is a loan-month panel. NB01's check found **100,000 rows and 65,057 unique IDs** (34,943 repeats), which confirms the sample is loan-month observations, not distinct loans. All portfolio-level figures in this README are sums over loan-month rows, not over distinct loans. Closing L11 requires loan-level deduplication, which this demonstration does not perform. Downstream artifacts must read the `input.unit_of_analysis_check` block in `ecl_results.json` before citing any portfolio count.

**L12 — Target construction: CLOSED.** NB01's check recorded that `TARGET` groups perfectly with `DPD_INT` (100% default rate at `DPD_INT=1`, 0.80% at `DPD_INT=0`). That is the signature of a **loan-month delinquency flag**, not a loan-level default flag. The consequence is recorded in NB02's `stage_disclosure`: Stage 3 is a **month-in-delinquency indicator**, not an IFRS 9 credit-impaired population. The 0.94% Stage 3 share is the share of loan-month observations in a delinquent reporting month, **not** the share of loans that have reached a credit event. This is the C6 limitation, and it is disclosed, not reclassified.

**What L12's closure changes.** Before the check, Stage 3 could plausibly be read as a credit-impaired population. After the check, that reading is not supportable on this data. The stage distribution is still computed and reported; it is reported with the meaning the evidence supports.

---

## The stage distribution, read correctly

| Stage | Share | What it means |
|---|---|---|
| Stage 1 | 89.15% | Not defaulted, not in the top-decile `pd_estimate` proxy |
| Stage 2 | 9.92% | Top-decile proxy by `pd_estimate` (SICR-by-construction, L2) |
| Stage 3 | 0.94% | `default == 1`, which is a **loan-month delinquency indicator**, not a credit event (L12 closed; C6) |

**Do not read "9.92% Stage 2" as "9.92% of the portfolio experienced a significant increase in credit risk."** It means the top-decile proxy assigned 9.92% of loans to Stage 2. IFRS 9 §5.5.9 requires assessing whether credit risk has *increased significantly since initial recognition*, using all reasonable and supportable information available without undue cost or effort. This dataset contains origination characteristics and a default outcome; it does not contain current credit scores, current delinquency status, or any observation of the borrower's circumstances at the reporting date. A true SICR assessment cannot be made with origination-only data. The proxy is a cross-sectional risk ranking, not a change-since-origination assessment.

**The 30-DPD backstop.** IFRS 9 §5.5.11 creates a *rebuttable* presumption that 30 days past due is a SICR trigger. This notebook applies the backstop without rebuttal, which is conservative (it may over-assign Stage 2) but is a simplification, not a standard-compliant implementation. AP-07 in A07 records the standard not met: **s.5.5.9 is not satisfied.**

---

## Scenario analysis (current run)

| Scenario | PD multiplier | LGD multiplier | Weight | ECL / EAD | ECL (total) |
|---|---|---|---|---|---|
| Baseline | 1.0× | 1.0× | 45% | 0.53% | $108.73M |
| Adverse | 1.8× | 1.2× | 30% | 1.13% | $232.50M |
| Severely Adverse | 3.0× | 1.5× | 15% | 2.14% | $439.31M |
| Tail Risk | 4.5× | 2.0× | 10% | 4.00% | $822.88M |
| **Weighted** | | | | **1.30%** | **$266.86M** |

**What the scenario design does and does not do.** IFRS 9 §5.5.18 requires incorporating forecasts of future economic conditions. In this pipeline, the economic conditions are narrated but not modelled: the multipliers are analyst-specified, not derived from a macro-to-PD linkage. Changing the macro narrative would not change the ECL. This is a methodology demonstration of the arithmetic of probability-weighted ECL, **not** an implementation of the economic linkage that §5.5.18 requires. Documented as L9.

**AP-05's status and why it is NOT_ASSESSED.** A07's AP-05 threshold is "≥1.5× historical (2008–2010 average)." The historical reference is not present in this dataset, and the data has no macro indicators. NB02 computes the Severely-Adverse / Baseline ratio of the same run (4.04×) and records it alongside a `NOT_ASSESSED` verdict with a `verdict_reason` explaining that the computed value is not the comparison the criterion names. A PASS or FAILED on the within-run ratio would claim adequacy the data cannot support.

---

## What the reconciliation changed

The pipeline was audited against the specifications, and the audit is documented in `A09 FM-REC-001`. The divergences fall into three resolution types, and each type is a different governance response:

| Type | Meaning | Example |
|---|---|---|
| **CODE** | Spec was right; code was fixed | D-01/D-02: NB01's PD construction used a sample-`max()` normalizer and un-clipped terms; fixed to the fixed-domain construction in A05 §3.1 |
| **SPEC** | Code was right; spec was fixed with rationale | D-03: A03 stated a single 20% missingness threshold; NB01 dropped at 50%. Resolved as a two-tier rule (>20% investigate, >50% drop) |
| **RECORD** | Divergence accepted and disclosed; no fix | D-07: AP-02 fires at 13.16% LGD. The threshold stands; the failure is recorded (A07's worked example becoming this run's actual result) |

**What the earlier pipeline reported, before reconciliation.** The pipeline as it stood before the audit reported:
- LGD of **44.29%**, characterized as "inside the 40–60% benchmark band."
- AP-05 severity of **1.27×**, characterized as below the 1.5× target.

Neither of those characterizations survives the reconciliation. The 44.29% LGD was from a different LGD construction (base 45% + adjustments) than the one A05 §4.1 specifies; the reconciled `lgd_final` is 13.16% and **fails** AP-02. The 1.27× severity was computed on a within-run ratio that A07's AP-05 does not name; the reconciled guard is **NOT_ASSESSED**. The "before/after" of these two numbers is the teaching pair — a specification set that catches its own pipeline in the act of reporting a number whose meaning does not match its label.

**What remains open.** A09 D-07 (AP-02 failure), D-08 (full `KNOWN_LEAKAGE` exclusion not yet implemented), and D-15 (AP-05 NOT_ASSESSED) remain open, each with its reason recorded. L11 remains confirmed open. The open rows are the reconciliation record's most important content: they show which gaps the pipeline can close and which it cannot.

---

## Regulatory posture

Each framework is assessed against what the project **actually demonstrates**, not what it would require in production.

| Regulation | Status | Notes |
|---|---|---|
| **IFRS 9** | Methodology demonstration only | ECL measurement, three-stage classification, and probability weighting implemented. SICR uses a proxy (top-decile, not true SICR). Stage 3 is a month-in-delinquency indicator (L12 closed). Not suitable for provisioning without recalibration. |
| **OSFI E-23** | Aligned with limitations | Data quality and documentation practices followed. Fair-lending testing not performed. Not validated for Canadian portfolios. |
| **SR 11-7** | Partially aligned | Model documentation and outcomes analysis implemented. **NB03 (independent validation) has not been written.** The verdict fields `ecl_results.json` reserves for NB03 (`risk_score`, `risk_rating`, `recommendation`, `validation_verdict`, `fairness_status`) are **reserved, not authored**. |
| **ECOA** | Not assessed | Dataset lacks protected-class attributes. |
| **Basel III** | Framework reference only | Capital framework concepts (CET1, RWA) are referenced but the pipeline does not implement a capital adequacy calculation. The CET1 diagnostic from earlier pipeline versions is not part of the reconciled pipeline. |

**On "aligned" vs "compliant."** The README uses "aligned" rather than "compliant." "Compliant with limitations" is a status an institution writes in a Validation Opinion, against its own regulatory obligations. A demonstration project cannot award itself that status. The pipeline's output artifacts forbid the token "Compliant" (see the claim-authorization discipline below).

---

## The claim-authorization discipline

Every notebook in this pipeline deliberately stops short of writing a compliance verdict.

- **NB01 and NB02** compute numbers and fire guards. They do not author verdicts. `ecl_results.json` includes `does_not_contain: [risk_score, risk_rating, recommendation, validation_verdict, fairness_status]` and an `ownership_note` stating that NB03 authors those fields.
- **NB02's `ecl_results.json`** is the NB03 contract. NB03 will read it, assert the verdict fields are absent, and write its own verdict file separately. `ecl_results.json` stays NB02-authored.
- **Every compliance status in this README** is a statement of scope, not a verdict. The verdict belongs to the analyst, in a Validation Opinion.

**The pipeline produces evidence, not verdicts.** The practical consequence: a reader who asks "is this IFRS 9 compliant?" will not find an answer here, because the project does not claim one. The answer belongs to an analyst, in a Validation Opinion.

---

## On the absence of a Validation Opinion (NB03)

**NB03 has not been written.** This is different from the earlier framing, which said the Validation Opinion was "N/A by design." It is not by design that NB03 is absent; it is the state of the project. The reconciled pipeline stops at NB02. `ecl_results.json` is the contract NB03 will consume. When NB03 is written, it will:

1. Read `ecl_results.json` and assert the `does_not_contain` fields are absent.
2. Author the validation verdict (`risk_score`, `risk_rating`, `recommendation`) and the fairness verdict (FD-05 at region level, or "Not Assessed" per the geographic-proxy degeneracy).
3. Engage with the guard states — AP-02 FAILED, AP-03 FAILED, AP-04 PASS, AP-05 NOT_ASSESSED — rather than re-derive them.
4. Write those verdicts to a separate file, not back into `ecl_results.json`, preserving the ownership boundary.

**Until NB03 exists, the pipeline produces evidence without a verdict.** That is a limitation of the project as it stands, and it is stated here rather than papered over.

**On the companion Lending Club project.** The Lending Club project (the companion repo) has a Validation Report because it is a *validated model*. The Fannie Mae project is a *framework* — a methodology demonstration, not a production model. When NB03 is written for this project, it will validate the framework's computations, not the model's fitness for a bank's portfolio. The distinction matters: a framework can be validated for arithmetic correctness while remaining unfit for production use.

---

## Notebooks

| Notebook | Focus | Outputs | Status |
|---|---|---|---|
| **NB01** `Notebook_01_Data_Preparation` | Load, sample, clean, construct PD/LGD, check L11/L12 | `data/fannie_mae_final_clean.csv` (hash `c0b5546e5bbd8a73`), `data/assumptions_register.csv`, `outputs/data_quality_report_enhanced.txt`, `outputs/data_cleaning_documentation.txt` | Reconciled |
| **NB02** `Notebook_02_ECL_Computation` | EAD, unconditional ECL, staging, stage multipliers, scenarios, A07 guards | `outputs/reports/ecl_results.json`, `logs/ecl_compute_audit_<run_id>.log` | Reconciled |
| **NB03** | (not yet written) | — | Planned |

**Run NB01, then NB02.** NB02 raises `FileNotFoundError` if NB01's clean frame is absent; it does not fall back to another data source. The clean frame is the contract.

### What each notebook teaches

- **NB01** — how a specification set becomes a checkable artifact: the L11 and L12 checks are recorded at load, not asserted after the fact; the PD construction is fixed-domain and reproducible across samples; the synthetic fallback is loud, recorded, and named so downstream cannot cite it as real.
- **NB02** — how a computation notebook reports what the pre-registered guards find, including the failures. AP-02 and AP-03 fire, AP-05 is NOT_ASSESSED, and the report says all three plainly. The notebook does not author a verdict; `ecl_results.json` names the fields it reserves for NB03.

---

## Governance artifacts (A01–A09)

The reconciled artifact set. Each carries a version; the set is summarized in **A09 FM-REC-001 `1.1.0-post-reconciliation`**, which is the entry point for understanding what the pipeline does versus what it was specified to do.

| ID | Artifact | What it records |
|---|---|---|
| **A01** | Problem Definition Record (`FM-PDR-001`) | The decision the analysis supports, the decision-maker, the boundary of what the analysis addresses |
| **A03** | Data Specification (`MAP-DS-FM-001`) | Provenance, sampling, missingness handling, leakage prevention, fitness-for-purpose |
| **A04** | Feature Decision Log (`FM-FDL-001`) | Per-feature inclusion/exclusion, availability at decision time, the `KNOWN_LEAKAGE` list |
| **A05** | Methodology Document (`FM-MD-001`) | PD, lifetime PD, staging, LGD, EAD, ECL order, scenarios, bounds — the mechanism |
| **A07** | Decision Criteria Register (`FM-DCR-001`) | Pre-registered guards AP-01 through AP-10; frozen before execution; the anti-gaming rule |
| **A08** | Method Specification (`FM-MS-001`) | Why each technique, what was rejected, what its limitations are — the judgment record |
| **A09** | Reconciliation Record (`FM-REC-001`) | Spec-vs-implementation divergences D-01 through D-16, their resolutions, and their post-reconciliation status |

The earlier twelve-artifact MAP list does not describe this project. The reconciled set is smaller and more checkable: seven artifacts, each with a defined role in the reconciliation.

### Key open rows in A09

| Row | Status | Why open |
|---|---|---|
| **D-07** (AP-02) | Open — disclosed failure | The threshold stands; the failure is recorded. Closing requires an A07 version bump with rationale, or an LGD construction change argued on its merits. |
| **D-08** (`KNOWN_LEAKAGE`) | Partially compliant | The full exclusion in the predictor matrix is not yet implemented; only `delinquency_state` is excluded. |
| **D-15** (AP-05) | Open — recorded state | The 2008–2010 comparison is unavailable. Closing requires an external historical ECL series. |
| **L11** (unit of analysis) | Confirmed open | Requires loan-level deduplication, which this demonstration does not perform. |

---

## Technical stack

- **Language:** Python 3.10+
- **Core:** pandas, numpy
- **Governance artifacts:** JSON and CSV, each carrying `run_id` and `notebook_version`
- **Reproducibility:** Every notebook run produces an audit log, a `run_id` on every artifact, and a SHA-256-16 hash on every saved file. The same random seed (42) is used throughout. The clean-frame content hash (`c0b5546e5bbd8a73`) allows run-to-run comparison.

---

## Key documents

| Document | Description |
|---|---|
| `outputs/reports/ecl_results.json` | NB02 → NB03 contract: computed values, guard verdicts, `does_not_contain` |
| `data/fannie_mae_final_clean.csv` | Clean frame (100,000 × 179; hash `c0b5546e5bbd8a73`) |
| `data/assumptions_register.csv` | Every threshold, parameter, and assumption |
| `outputs/data_quality_report_enhanced.txt` | Missingness tiers, indicators created |
| `outputs/data_cleaning_documentation.txt` | Imputation and winsorization detail |
| `logs/ecl_audit_trail_*.log` | NB01 run logs |
| `logs/ecl_compute_audit_*.log` | NB02 run logs |
| `governance/` | A01–A09 artifact set |

---

## Related repositories

- [model-analysis-package](https://github.com/MiltonGreat/model-analysis-package) — the MAP anchor: the governance framework and package deliverables
- [lending-club-model-validation](https://github.com/MiltonGreat/credit-risk-model-validation) — the companion independent validation

## License

MIT
