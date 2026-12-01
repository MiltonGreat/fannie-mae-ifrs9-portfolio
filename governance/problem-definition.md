# Problem Definition Record (A01) — Pre-Execution Plan

> **Variant note.** This is the pre-code planning record (variant b).
> Execution results, findings IDs, and observed values are deliberately absent;
> they appear in the annotated/reconstructed variant (variant a) used for comparison.
> Required metadata fields below are declared empty by design — a plan names its
> fields before it has values for them.

## Metadata

| Field | Value |
|---|---|
| Document ID | FM-PDR-001 |
| Version | 1.0.0-pre-execution |
| Run ID / Timestamp | *populated at execution run* |
| Author | *populated at execution run* |
| Project scope | IFRS 9 ECL methodology demonstration (public data) |
| Regulatory alignment references | OSFI E-23, SR 26-2, ECOA (illustrative/defensibility alignment; not a compliance certification) |
| Cross-referenced artifacts | FM-DCR-001, FM-CFR-001, FM-AR-001, A03, A14, A16 (see Artifact Register) |

### Artifact Register (planned)

| ID | Artifact | Status at pre-execution |
|---|---|---|
| FM-DCR-001 | Data Control Register | planned |
| FM-CFR-001 | Constraint & Findings Register | planned |
| FM-AR-001 | Approval Record | planned |
| A03 | Data Specification | planned |
| A14 | Findings Register | planned |
| A16 | Remediation Plan | planned |

> **Governance & scope notice.** This document defines intended design, governance
> purpose, and auditability for a methodology demonstration on public data. It is
> not a production allowance and not an independent validation opinion. No figure
> in this record is decision-grade until the pre-execution verifications in §4 and
> §5 are closed.

## 1. What business problem does the model address?

*Design purpose.* Define a transparent, reproducible IFRS 9 ECL demonstration
framework (ECL = PD × LGD × EAD, probability-weighted across scenarios, with
stage allocation) showing how allowance calculations, stress/scenario mechanics,
and audit trails are structured to support defensibility against OSFI E-23,
SR 26-2, and ECOA principles.

*Planned execution context.* A small bank must recognize an allowance for expected
credit losses on its mortgage portfolio and demonstrate to its regulator that the
allowance is defensible. The project **will produce** an ECL figure on public
Fannie Mae data, with a documented audit trail sufficient for internal and
regulatory review. It is a demonstration of methodology, not a production
allowance, and not an independent validation opinion.

## 2. What decisions does the model support?

| # | Decision | Decision-maker | Frequency | What the analysis contributes |
|---|---|---|---|---|
| D1 | ECL allowance to recognize this period | CFO / Controller | Quarterly | A reproducible ECL figure and audit trail usable as a benchmark against the production allowance; does **not** set the allowance. |
| D2 | Whether the allowance is adequate under stress | CRO / Treasurer | Quarterly | Scenario-weighted ECL under stated stress multipliers; does **not** calibrate the stress. |
| D3 | Whether CET1 capital is adequate under stress | CRO / Treasurer | Quarterly | Feeds D2 output into the capital-adequacy discussion; separate from D1 because it is a capital, not provisioning, decision. |
| D5 | Whether the model is fit for continued use | Model Risk Committee | Annual | Evidence that arithmetic, staging, and guardrails behave as designed; informs but does not decide fitness. |

*Note on decision scope (D4 removed).* An earlier draft listed a fifth decision —
"whether to adjust underwriting standards," Chief Credit Officer, annual. It is
removed here deliberately. An ECL demonstration on public U.S. data does not reach
a Canadian underwriting-standard decision: the analysis contributes no evidence
that bears on that choice. Keeping it would model the exact failure this record
exists to prevent — a topic dressed as a decision. Decision IDs are retained as
D1, D2, D3, D5 so cross-references in later artifacts remain stable; the gap at D4
is intentional and traceable to this note.

*Planned outputs (demonstration scope).* The pipeline is designed to emit PD, LGD,
EAD, staging, and probability-weighted ECL as evidence that the arithmetic works.

## 3. What decisions does the model **not** support?

The model will not support: individual loan pricing or underwriting; regulatory
capital under Basel III IRB; compensation or performance evaluation; fair lending
compliance certification; any decision affecting a specific borrower; or Canadian
portfolio decisions without recalibration.

The pipeline will not support: a production ECL estimate, a provisioning decision,
a capital adequacy determination, or a regulatory compliance claim.

The pipeline will not decide whether the framework is approved, whether the
methodology is production-ready, whether the ECL estimate is correct, or whether
the framework is IFRS 9-compliant. Those judgments will belong to the analyst in
the Approval Record (FM-AR-001) and to any independent validation opinion.

## 4. What is the population and unit of analysis?

*Planned population parameters.*

| Field | Value |
|---|---|
| Source population | Fannie Mae Single-Family Loan Performance (public tape; train4.csv) |
| Full population size | 1,672,822 rows |
| Sample size (planned) | 100,000 rows |
| Sample method | Random, seed 42 (unstratified) |
| Sample-quality check | Sample target rate to be compared against the population rate; the population rate is a pre-registered expectation of approximately 1% (near 0.94–0.95%), to be confirmed at execution |

*Pre-registered expectation.* The population default rate is expected to be
approximately 1% (near 0.94–0.95%). This is a forward expectation carried into
the plan so that the sample can be checked against it; it is not an observed
result. The value is confirmed or corrected at execution and recorded in the DCR.

*Scope and sampling notes.* Population covers U.S. single-family mortgages from
Fannie Mae tapes; it excludes Canadian portfolios, commercial mortgages, and
other loan types. Conclusions are illustrative for a Canadian bank, not
transferable (L8 in FM-CFR-001).

*Unit of analysis — verification plan (pre-execution).* The pipeline **will treat**
each row in train4.csv as one loan observation **only after verifying** that
train4.csv is loan-level. Fannie Mae source data is a loan-month file, in which
each row is a loan's status in a reporting month. If train4.csv preserves that
structure, the 100,000-row sample will be 100,000 loan-month observations, not
100,000 distinct loans, and all portfolio figures will be recomputed on a
loan-level basis. If unresolved, this is recorded as Limitation L11 in the CFR.

## 5. What is the target?

*Planned target specification.*

| Field | Value |
|---|---|
| Target | TARGET (binary) |
| Threshold / framing | 16+ days-past-due (earlier than IFRS 9's 30-day SICR trigger); TARGET and DPD_INT expected in train4.csv |
| Exclusions | No rows excluded (planned 100,000 retained) |

*IFRS 9 staging and threshold alignment.* The 16+ day threshold is earlier than
IFRS 9's 30-day rebuttable presumption for Stage 2 (SICR) and the typical 90-day
credit-impaired alignment for Stage 3. Stage 3 in this pipeline is a conservative
demonstration proxy, not IFRS 9 Stage 3 (C6 / L2 in FM-CFR-001).

*Target definition — verification plan (pre-execution).* The pipeline will
determine, before relying on TARGET, whether it is (a) a loan-month delinquency
flag, (b) a loan-level default flag, or (c) a hybrid. If (a), the target rate is
a **delinquency rate**, not a default rate, and the staging logic (delinquency_state
= default × 5) will be revised. If (b), the target rate is a default rate but
current-status rows carry TARGET = 0 even for loans that later default, making it
a current-status flag. If unresolved, this is recorded as Limitation L12 in the CFR.

> **Terminology note.** The ~1% rate (near 0.94–0.95%) is a *pre-registered
> expectation*, stated here as a candidate default rate pending L12 resolution.
> It is not called a confirmed default rate until (i) the execution-time check
> against the population confirms the figure and (ii) L12 closes on whether
> TARGET is a default or delinquency flag. If L12 resolves to (a), the figure is
> reclassified as a delinquency rate and the staging logic is revised.

## 6. What are the constraints?

| Constraint | What it means |
|---|---|
| Public dataset | Fannie Mae Single-Family Loan Performance; no proprietary bank data |
| U.S. data only | No Canadian portfolio validation (L8) |
| No current credit characteristics | SICR uses a top-decile proxy, not an observed measurement (L2) |
| No direct protected attributes | Fairness testing is geographic-proxy only (L7) |
| No macro indicators | Scenario multipliers are analyst-specified, not calibrated to macro variables (L9) |
| Methodology demonstration, not production | Parameters are specified, not fitted; ECL is illustrative, not a forecast |

*Constraint governance note.* These constraints are dataset, provenance, and
demonstration-scope boundaries, not coding defects; production deployment would
require verified data lineage and calibration not present here.

## 7. What happens if the model is wrong?

*Consequence.* The model's output is an ECL figure. If wrong, the consequence is
a misstated allowance: the bank provisions too little (understating expected
losses, overstating capital) or too much (overstating losses, understating
distributable earnings).

*Pre-registered guardrails.*

| Criterion | Threshold | Source |
|---|---|---|
| AP-02 (LGD band) | 40%–60% target; 30%–70% failure | DCR §3.3 |
| AP-03 (EAD ratio) | 60%–75% target; 50%–85% failure | DCR §3.3 |
| AP-04 (ECL ratio of EAD) | 1%–3% target; 0.5%–5% failure | DCR §3.3 |

*Designed escalation and traceability.* Success for this demonstration is not
"all guards PASS," but that the guards fire as designed — including guards that
fire because the data has a known property (AP-03 is expected to fire because the
portfolio is young; that is the guard working correctly, not the pipeline failing).
When a guard fires outside its target band, the pipeline will log a WARNING and
record the value in the DCR; when it fires outside its failure band, the pipeline
will log an ERROR and route the finding to the Findings Register (A14) and the
Remediation Plan (A16).

*Compensating mitigants.* Three. First, the model is a demonstration, not a
production allowance; the approval record (FM-AR-001) will be a methodology
acceptance, not an accounting sign-off. Second, the register guards fire on
parameter values outside target/failure bands and route to A14/A16. Third, the
target and unit-of-analysis ambiguities (L11, L12) are disclosed in the CFR and
the Data Specification, so a reader who relies on the ECL figure is told what the
figure's target definition does and does not support. The model's wrongness is
bounded by these mitigants, not eliminated by them.
