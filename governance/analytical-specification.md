# Method Specification (A08) — Pre-Execution

> **Variant note.** Pre-code method specification (variant b). This document records the
> *judgment* behind each technique: what was chosen, why, what was rejected, and what its
> limitations are. It does **not** restate the mechanism — formulas, order of operations,
> and parameter values live in A05 (Methodology Document) and the DCR (parameter record);
> this document cites them. A reader checks *reasoning* here and *reproducibility* there.

| Metadata Field | Value |
| :--- | :--- |
| **Document ID** | `FM-MS-001` *(proposed; confirm before cross-referencing)* |
| **Version** | `1.0.0-pre-execution` |
| **Run ID / Timestamp** | *(populated only when reviewed against an execution artifact)* |
| **Author / Owner** | *(populated at execution run)* |
| **Project Scope** | IFRS 9 ECL Methodology Demonstration (Public Data) |
| **Artifact Type** | Planning specification — records technique choices and rationale |
| **Regulatory Alignment** | IFRS 9, OSFI E-23, SR 26-2, ECOA *(illustrative alignment; not a compliance certification)* |
| **Cross-Referenced Artifacts** | `FM-PDR-001` (A01), `FM-AS-001` (A02), `MAP-DS-FM-001` (A03), `FM-FDL-001` (A04), A05 (Methodology), `FM-DCR-001` (A07), `FM-CFR-001` |

> **Governance & Scope Notice.** This document records the method choices as judgments.
> A choice not recorded cannot be reviewed; a choice recorded without its rejected
> alternatives cannot be distinguished from the only option. Every technique entry below
> states: the technique, the rationale, the alternatives considered and why rejected, and
> the limitations. Parameter values are cited from the DCR, not restated.

### How to read this document

Each technique family (§2–§7) uses the same four-field structure:

| Field | What it records |
| :--- | :--- |
| **Technique** | What will be used (named, with a pointer to A05 for mechanism) |
| **Rationale** | Why this technique, in terms of the decision it informs (A01 §2) |
| **Alternatives considered** | What was rejected and why |
| **Limitations** | What the technique cannot do, and the CFR limitation ID |

Where the method's output is a number that means something other than what it appears to
mean, that is stated explicitly (the model paragraph is §3.1's lifetime-PD cap).

---

## 1. Scope and the configuration record

The pipeline's parameters are frozen in the `IFRS9Config` record (DCR §3). That record is
the **parameter register**, not the method specification: it states the values, not the
judgment. This document supplies the judgment; A05 supplies the mechanism.

**Configuration record — values frozen (cited, not decided here):**

| Parameter | Value | Where decided |
| :--- | :--- | :--- |
| PD observation window | 12 months | DCR §3 |
| Mortgage term | 30 years | DCR §3 |
| PD floor / cap | 0.0001 / 0.20 | DCR §3; rationale §3.1 |
| Base LGD | 45% | DCR §3; rationale §4.1 |
| LGD floor / cap | 0.10 / 0.90 | DCR §3; rationale §4.1 |
| Prepayment / curtailment rate | 8% / 2% annual | DCR §3; rationale §4.2 |
| EIR | 3.5% | DCR §3; rationale §6.1 |

**Status: Decided (values cited from DCR; rationale in §§3–6).**

---

## 2. PD technique

**Technique.** Analyst-specified additive risk score over four origination features
(FICO, LTV, DTI, AGE), linearly mapped to a PD. Not a fitted model. Mechanism: A05 §3.1.

**Rationale.** The decision PD informs (A01 §2, D1–D3) needs a PD that is *transparent and
reproducible* from stated rules, because the demonstration's purpose is to show that the
arithmetic and audit trail work — not to maximize discrimination. A specified formula can
be read line-by-line by a reviewer; a fitted model cannot.

**Alternatives considered.**
- *Logistic regression against the observed default target.* Rejected: the target's
  construction is unverified (L12), so a fitted model would calibrate to a label of unknown
  meaning. Fitting to an unverified label produces a confident-looking parameter that
  cannot be defended.
- *A single-feature PD (FICO only).* Rejected: it would make the multi-feature arithmetic
  (the thing the demonstration exists to show) invisible.
- *No PD cap, using raw formula output.* Rejected: the formula can produce extreme values
  for outlier inputs; the cap is a stability bound (see §3.1 for its cost).

**Limitations.** PD is not calibrated (parameters specified, not fitted); the cap masks
tail convexity (L6); the lifetime horizon is a demonstration exponent, not loan maturity
(see §3.1). ID: L2, L6.

**Status: Decided for technique and rationale; alternatives recorded above.**

---

## 3. Lifetime PD and the cap (the model paragraph)

**Technique.** Lifetime PD by composition: `lifetime_pd = 1 − (1 − pd)^30`, clipped to
`[0.0001, 0.20]`. Mechanism: A05 §3.2.

**Rationale.** Composition is the standard cumulative-probability form for "at least one
default across n periods." It is simple enough to audit and produces a lifetime figure
from the per-period PD.

**Alternatives considered.**
- *A true multi-period PD from a term structure.* Rejected for this demonstration: it would
  require observed transition or hazard data the public dataset does not provide.
- *No lifetime composition (use per-period PD throughout).* Rejected: IFRS 9 Stages 2–3
  are lifetime-loss concepts; using per-period PD would misstate the staging logic.

**Limitations — and the cap effect, stated explicitly.** Lifetime PD is 20.00%, which is
*exactly the cap*. The code computes `1 − (1 − pd)^30` and clips to `pd_cap = 0.20`; the
unclipped value is higher — approximately `1 − (1 − 0.0095)^30 ≈ 25.1%` at a per-period PD
of 0.95% (confirm the exact per-period PD and the exponent horizon against A05 §3.2 before
execution; the exponent is 30 annual periods there, and a 360-month horizon would change
the number substantially). The notebook prints "Lifetime PD (30 years, clipped): 20.00%" —
the word *clipped* is doing a lot of work. **A 20% lifetime PD that is silently a cap is
not a calibrated parameter; it is a parameter set by the cap.** The pre-cap value is
disclosed as L6 in `FM-CFR-001`; the ECL understates tail loss for every loan whose
unclipped lifetime PD exceeds 20%, and that population must be reported with the ECL. A
reader must not read 20.00% as the method's output — it is the method's ceiling.

**Status: Decided for technique; cap effect recorded above; pre-cap disclosure deferred to
CFR L6 and DCR.**

---

## 4. LGD and EAD technique

### 4.1 — LGD

**Technique.** Base 45% plus additive age/LTV/property adjustments, clipped `[0.10, 0.90]`.
Mechanism: A05 §4.1.

**Rationale.** Additive adjustments are legible and can be audited against recovery
intuition; the floor/cap are safety bounds. For a demonstration, specified adjustments show
the LGD arithmetic without implying empirical calibration.

**Alternatives considered.**
- *Fit adjustments against observed recovery cash flows.* Rejected: the public data lacks
  realized post-default recovery data (D-series; A03 §9.4).
- *A single constant LGD.* Rejected: it would hide the relationship between LGD and loan
  characteristics that the staging/ECL arithmetic depends on.

**Limitations.** LGD shares age and LTV inputs with PD, so "PD–LGD correlation" is
definitional, not empirical (L1, L3); adjustments are not calibrated (L3). The floor and
cap are conventional, not derived. ID: L1, L3.

### 4.2 — EAD

**Technique.** `ORG_UPB × prepayment_factor × curtailment_factor`, `ccf = 0` for term
mortgages. Mechanism: A05 §4.2.

**Rationale.** Term mortgages have no undrawn commitment, so `ccf = 0` is a definitional
choice, not a modeling one; the prepayment/curtailment factors approximate balance run-off.

**Alternatives considered.**
- *A nonzero CCF.* Rejected: it would misstate a term mortgage's exposure.
- *Empirical balance-run-off curves.* Rejected: not available from the public tape (L4).

**Limitations.** The 8%/2% rates are historical averages, not calibrated to this portfolio
(L4). ID: L4.

**Status: Decided for both; limitations recorded.**

---

## 5. Staging technique (and the config divergence)

**Technique (decided).** Stage 3 = `default == 1` (conditional on L12); Stage 2 = top
decile of non-Stage-3 loans by `pd_estimate`; Stage 1 = all others. Mechanism: A05 §3.3.

**Rationale.** The dataset lacks observed SICR migration, so a quantile proxy is the only
available construction. Top-decile is transparent and reproducible; a reader can see
exactly which loans enter Stage 2.

**Alternatives considered.**
- *Threshold-based staging using config thresholds.* Rejected: a fixed threshold on
  `pd_estimate` would depend on the sample's PD distribution (which is itself a function of
  the fixed normalizer, A05 §3.1) and would make the Stage 2 fraction vary arbitrarily
  across samples; the quantile rule makes it fixed at 10% by construction, which is the
  intended demonstration behavior.
- *Observed credit deterioration.* Not available (L2).

**Limitations.** Stage 2 is SICR-by-construction, not observed deterioration (L2); Stage 3
is a construction (C6), and its equivalence to `default == 1` depends on L12 resolving
TARGET to a default flag.

**Divergence to record (not a method choice).** `IFRS9Config` defines `stage1_threshold`
and `stage2_threshold`, but the staging logic uses the quantile rule and does not read
them. This is **not** a limitation of the method — the method is the quantile rule. It is a
**spec-vs-implementation gap**: the configuration contains thresholds that do not drive
staging, so a validator reading the config would assume they do. Resolution is one of:
(a) remove the unused thresholds from `IFRS9Config`, or (b) record the divergence in the
DCR as a finding. This document states the method as the quantile rule; it does not record
the thresholds as live method choices.

**Status: Decided for the staging rule; divergence to be resolved in DCR (remove or log).**

---

## 6. ECL computation, scenarios, and discounting

### 6.1 — Discounting

**Technique.** Single-period discount factor `1/(1 + 0.035)`, 3.5% EIR.

**Rationale.** A single-period collapse keeps the demonstration arithmetic legible; 3.5%
is an industry-average EIR.

**Alternatives considered.** Multi-period discounting of each period's expected loss;
rejected because the demonstration is one-period by design (see limitations) and the data
lacks portfolio-specific EIR.

**Limitations.** The single-period collapse is a methodological choice and its consequence
is L5; 3.5% is conventional, not the portfolio's EIR. ID: L5.

### 6.2 — Scenario weighting

**Technique.** Four scenarios with analyst-specified weights and PD/LGD multipliers,
weights summing to 1.0. Mechanism: A05 §5.2.

**Rationale.** Probability-weighted scenarios are an IFRS 9 requirement; specified weights
show the mechanics without implying macro calibration.

**Alternatives considered.** Macro-linked scenario weights; rejected because the data lacks
macro indicators (L9).

**Limitations.** Weights and multipliers are assumptions, so scenario severity is
directional (L9). ID: L9.

**Status: Decided for both; limitations recorded.**

---

## 7. Summary of techniques, alternatives, and limitations

| # | Technique | Chosen | Principal alternative rejected | Limitation IDs |
| :--- | :--- | :--- | :--- | :--- |
| 1 | PD | specified additive score | logistic regression on unverified target | L2, L6 |
| 2 | Lifetime PD | composition + cap | term-structure PD; no composition | L6 |
| 3 | LGD | additive adjustments | fitted recovery model; constant LGD | L1, L3 |
| 4 | EAD | UPB run-off factors, ccf=0 | nonzero CCF; empirical run-off | L4 |
| 5 | Staging | quantile top-decile | threshold-based staging | L2, C6 |
| 6 | Discounting | single-period, 3.5% EIR | multi-period discounting | L5 |
| 7 | Scenarios | specified weights/multipliers | macro-linked weights | L9 |

---

## 8. Deferral and open-item register

| # | Item | Deferred to | Owner | Trigger |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Confirm per-period PD and exponent horizon for the lifetime-PD example (§3) | A05 §3.2 / NB03 | [ANALYST] | NB03 spec |
| 2 | Pre-cap lifetime-PD disclosure and capped-population reporting (§3) | CFR L6 / DCR | [ANALYST] | before execution review |
| 3 | Resolve staging config divergence — remove thresholds or log gap (§5) | DCR | [ANALYST] | before DCR MAJOR bump |
| 4 | Confirm document ID `FM-MS-001` (§metadata) | — | [ANALYST] | before cross-reference |

---

## 9. Document control

| Field | Value |
| :--- | :--- |
| **Document ID** | `FM-MS-001` *(proposed)* |
| **Version** | `1.0.0-pre-execution` |
| **Status** | Pre-execution method specification. Records technique judgments; mechanism and parameter values are cited from A05 and DCR. |
| **Owner** | *(populated at execution run)* |
| **Supersedes** | — |
| **Related documents** | A01, A02, A03, A04, A05, A07, CFR |
| **Next review** | At the next DCR MAJOR bump, or when §8 items 1–3 close |
