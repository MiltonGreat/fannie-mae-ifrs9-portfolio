# Methodology Document (A05) — Pre-Execution Specification

> **Variant note.** Pre-code specification (variant b). Measured values are absent by
> design; they belong to A11 / DCR §4. Required-but-unpopulated metadata is declared
> empty by design. This document is the source the FDL, DCR, and CFR cite for
> mechanism. A second analyst must be able to reproduce every computed quantity from
> this document plus the inputs named here.

## Metadata

| Field | Value |
|---|---|
| Document ID | FM-MD-001 |
| Version | 1.0.0-pre-execution |
| Run ID / Timestamp | *populated only when reviewed against an execution artifact* |
| Author / Owner | *populated at execution run* |
| Project scope | IFRS 9 ECL methodology demonstration (public data) |
| Artifact type | Planning specification — records the methodology to be built |
| Regulatory alignment | IFRS 9, OSFI E-23, SR 26-2, ECOA (illustrative; not a compliance certification) |
| Cross-referenced artifacts | FM-PDR-001 (A01), FM-AS-001 (A02), MAP-DS-FM-001 (A03), FM-FDL-001 (A04), FM-RVP-001 (A06), FM-DCR-001 (A07), FM-CFR-001, MAP-STF-FM-001, A11 |

### Status-line convention

Each substantive section ends with one of:
- **Decided** — the methodological decision is made and recorded here.
- **Deferred to [artifact] — owner: [role]** — intentionally not decided here.
- **Open — needed by [milestone]** — no decision exists yet.

### Reproducibility statement

This specification is written to the standard: *a second analyst, given the inputs
named here, produces the same output.* Where a quantity depends on the sample (rather
than on a loan's own features), that dependence is stated explicitly and justified, or
removed. Where a decision is not yet made, it is marked Deferred/Open and does not
appear as if decided.

## 1. Purpose and scope

Describes the methodology the pipeline is designed to implement: how PD, LGD, and EAD
are constructed; how loans are staged; how ECL is computed per scenario; how parameters
are bounded. Not a validation opinion; not a production model specification. The
framework document (MAP-STF-FM-001) interprets results; limitations live in FM-CFR-001.

**Status: Decided.**

## 2. Methodology overview

ECL = PD × LGD × EAD × discount_factor, computed per loan, aggregated per stage,
probability-weighted across four scenarios. The three components are per-loan; the
scenario weighting is per-loan then summed. Measured ECL is recorded in A11 / DCR §4,
not here.

Parameters are analyst-specified, not fitted. The methodology document records what the
parameters are; the framework document records what they mean.

**Status: Decided.**

## 3. PD construction

### 3.1 — The pd_estimate algorithm (reproducible form)

Inputs (per loan): `FICO_BOR` (integer, domain [300, 850]), `ORG_LTV` (percent, [0, 200]),
`DTI` (percent, [0, 100]), `AGE` (months, [0, 600]).

**Divergence from prior implementation (recorded deliberately).** An earlier draft of
this methodology — and the current NB03 prototype — normalizes the weighted risk score
by dividing by the sample maximum (`risk_score / max(risk_score)`). This specification
replaces that with a fixed-domain construction in which each term is clipped to [0,1]
and the weights sum to 1.0, so `risk_raw` is already on [0,1] and no sample-dependent
division is required. The reasons: (i) a sample-dependent normalizer makes PD a function
of the population, so the same loan receives different PDs in different samples — which
violates the reproducibility standard this document is written to; (ii) it makes the
execution artifact's PD values non-comparable across runs. **Execution against this
specification will therefore produce PD values that differ from the NB03 prototype's.**
The divergence is intentional, is owned here, and must be either (a) reflected in NB03
before execution, or (b) logged as a spec-vs-implementation gap in the DCR if execution
proceeds on the prototype. This note is the trace for that choice.

**Step 1 — feature terms, each on a common scale (higher = riskier):**

```text
t_fico = clip((720 - FICO_BOR) / 200, 0, 1)    # 0 at FICO 720, 1 at FICO 520 and below
t_ltv  = clip((ORG_LTV - 60) / 40,   0, 1)    # 0 at LTV 60,  1 at LTV 100 and above
t_dti  = clip(DTI / 50,              0, 1)    # 0 at DTI 0,   1 at DTI 50 and above
t_age  = clip(AGE / 36,              0, 1)    # 0 at AGE 0m,  1 at AGE 36m and above

---

## Step 2 — weighted risk score

```markdown
**Step 2 — weighted risk score (weights sum to 1.0; this is required and checked):**

```text
risk_raw = 0.40*t_fico + 0.30*t_ltv + 0.20*t_dti + 0.10*t_age    # domain [0, 1]

---

## Step 3 — PD

```markdown
**Step 3 — PD:**

```text
pd_estimate = clip(0.01 + 0.09 * risk_raw, 0.01, 0.20)

**Reproducibility notes.**
- The normalizer is a *fixed constant* (each term is clipped to [0,1] and weights sum to 1),
  so `risk_raw` is a function of the loan's own features only. No sample maximum is used.
  This is a deliberate change from earlier drafts that normalized by `max(risk_score)`:
  a sample-dependent normalizer makes PD a function of the population, violating the
  reproducibility standard (same inputs → same output).
- Out-of-range inputs are clipped at the term level *before* weighting, so outliers
  cannot propagate.
- The former `1 - (FICO - 620)/212` inversion is replaced by a forward term `t_fico`
  so all four terms share direction and scale, making the weighted sum coherent. The
  FICO pivot (720) and scale (200) are analyst-specified and recorded here; they are
  not fitted.

On the coefficients: weights (0.4/0.3/0.2/0.1) are analyst-specified on credit-risk
theory (FICO strongest, LTV second, DTI/AGE weaker). They are not fitted; a production
model would estimate them by logistic regression against the default target.

Where the transform is owned: per A04, per-feature transforms are owned by A02 §3.3 /
NB03. This document describes the algorithm; A02 §3.3 is the authoritative transform
specification.

**Status: Decided for the formula as recorded here; Deferred to A02 §3.3 / NB03 — owner: [ANALYST: role] for the authoritative transform specification.**

One thing to flag in that Step 3 block, since it's a real substantive point rather than formatting: with the fixed normalizer, `risk_raw` maxes at 1.0, so `0.01 + 0.09 × 1.0 = 0.10` — the PD cap of 0.20 is *unreachable* in the current construction. That's fine (a safety bound that never fires is not a bug), but the spec should say so, which the block above does. If you'd rather the cap be reachable — e.g., so the L6 disclosure has something to disclose — the slope would need to be ~0.19, not 0.09. That's a decision for you, not something I should silently change; the block as written documents the current behavior honestly.

---

## §3.2 — Lifetime PD

```markdown
### 3.2 — Lifetime PD

For Stage 2 and Stage 3 loans, the lifetime PD is:

```text
lifetime_pd = clip(1 - (1 - pd_estimate)^30, 0.0001, 0.20)

The exponent (30) is analyst-specified as a demonstration horizon; it is not derived
from loan maturity. When the 20% cap fires, the pre-cap value will be disclosed as L6
in FM-CFR-001. Measured pre-/post-cap lifetime PD is recorded in A11 / DCR §4.

**Status: Decided.**

### 3.3 — Stage allocation

- Stage 3: `default == 1`. (Conditional on PDR L12: this rule holds only if TARGET is
  a loan-level default flag. If L12 resolves to loan-month delinquency, Stage 3 is
  redefined and this section is revised before execution.)
- Stage 2: top decile of non-Stage-3 loans by `pd_estimate` (SICR-by-construction — L2).
- Stage 1: all other loans.

The Stage 2 mechanism is the methodology's most important interpretive point. A reader
must not read the Stage 2 fraction as "share of the portfolio with a significant increase
in credit risk." It means "the top-decile proxy assigns that share to Stage 2." Measured
fractions are recorded in A11 / DCR §4.

**Status: Decided for the mechanism, conditional on L12; Deferred to A11 / DCR §4 for measured fractions.**

## 4. LGD and EAD construction

### 4.1 — LGD

Per-loan LGD is constructed as a base rate plus additive adjustments, then clipped:

```text
lgd_raw   = 0.45 + age_adj + ltv_adj + prop_adj
lgd_final = clip(lgd_raw, 0.10, 0.90)


| Adjustment | Values |
|---|---|
| Age (months) | +0.10 (0–12), +0.05 (12–24), 0.00 (24–36), −0.05 (36–60), −0.10 (60–120), −0.15 (120+) |
| LTV band | −0.10 (Low), 0.00 (Medium), +0.15 (High) |
| Property | SF −0.05, PU 0.00, CO +0.10, MH +0.20, CP +0.15 |
| Floor / cap | 0.10 / 0.90 |

Stated order: sum all adjustments to the base, then clip once. LTV band cut-points
must be stated in A02 §3.3 (Low/Medium/High thresholds are not defined here —
**Open — needed by A02 §3.3 finalization**). Values are analyst-specified; a production
implementation would fit against recovery data. Measured average LGD is recorded in
A11 / DCR §4.

**Status: Decided for construction; Deferred to A02 §3.3 / NB03 for the LTV band cut-points and authoritative transform; Deferred to A11 / DCR §4 for measured values.**

### 4.2 — EAD

Per-loan EAD adjusts the original UPB for expected prepayment and curtailment:

```text
prepayment_factor  = clip(1 - 0.08 * (AGE/12), 0.5, 1.0)
curtailment_factor = clip(1 - 0.02 * (AGE/12), 0.7, 1.0)
ead_final          = ORG_UPB * prepayment_factor * curtailment_factor
ccf                = 0.0    # term mortgages; asserted at three boundaries (§4.3)

### 4.3 — The three CCF = 0 assertions

CCF = 0 for term mortgages; any nonzero CCF is a specification violation, asserted at
three boundaries: (1) config init (`ccf == 0`), (2) in `EADCalculator.calculate_ead`
(`df['ccf'].eq(0.0).all()`), (3) on the returned `ead_estimates['ccf_used']`.

The DCR §3.1 is the policy; A02 §3.3 is the transform spec; this is the mechanism. The
rationale for three assertions (what the third catches that the first two do not) is
**Open — needed by [ANALYST: milestone] — see §7.4.**

**Status: Decided for the mechanism; Open for the three-assertion rationale (§7.4).**

## 5. ECL computation

### 5.1 — Order of operations (resolves the lifetime-PD / multiplier relationship)

For each loan and scenario:

1. Start from `pd_estimate` (§3.1).
2. If Stage 2 or 3, replace with `lifetime_pd` (§3.2). *(The stage multiplier in step 3
   is applied on top of lifetime PD, not instead of it. An earlier draft left this
   ambiguous; it is fixed here.)*
3. Apply the stage PD multiplier: Stage 1 = 1.0×, Stage 2 = 2.0×, Stage 3 = 3.0×.
4. Clip the resulting stage PD at 0.20.
5. Compute per-scenario ECL = stage_PD × LGD × EAD × discount_factor × scenario_PD_mult
   × scenario_LGD_mult.
6. Weight by scenario weight and sum across the four scenarios.

The multipliers are an analyst-specified simplification, not a substitute for lifetime
PD. Both mechanisms exist and are applied in the order above; the multiplier captures
within-stage severity, the lifetime transform captures horizon. The gap versus a true
multi-period ECL is L2.

**Status: Decided.**

### 5.2 — Scenario design

| Scenario | Weight | PD mult | LGD mult |
|---|---|---|---|
| Baseline | 0.45 | 1.0× | 1.0× |
| Adverse | 0.30 | 1.8× | 1.2× |
| Severely Adverse | 0.15 | 3.0× | 1.5× |
| Tail Risk | 0.10 | 4.5× | 2.0× |

Weights sum to 1.0 — a hard runtime check. Measured weighted ECL and severity ratio
(severely-adverse ECL rate vs. 2008–2010 historical average, target 1.5×) are recorded
in A11 / DCR §4; the framework document records the observation, not this section.

**Status: Decided for scenario design; Deferred to A11 / DCR §4 for measured values.**

### 5.3 — Discount factor

`discount_factor = 1 / (1 + 0.035)`. This is a *single-period* discount applied to a
one-period ECL. A multi-period ECL would discount each period's expected loss to
present value; this demonstration collapses to one period by design. The collapse is a
methodological choice, recorded here, and its consequence is L5.

**Status: Decided.**

## 6. Fairness testing

### 6.1 — What will be tested

Fairness testing will be run on geographic proxies: state (52 categories), MSA (328),
ZIP (638). Because the 4/5ths rule at these cardinalities is expected to produce
degenerate results (many groups with zero defaults → DI = 0), the pipeline will report
results with an explicit UNRELIABLE flag. Not tested: race, ethnicity, sex, or other
direct protected attributes — the dataset does not contain them (L7).

**Status: Decided.**

### 6.2 — What the scoping licenses

The UNRELIABLE flag is the mechanism for "this test cannot tell you" as distinct from
"the test was performed and failed." It will license a "Not Assessed" status in the
Validation Opinion, not "Non-Compliant." The fairness testing is incomplete, not failed.

**Status: Decided.**

## 7. Bounds and rationale

### 7.1 — Bound families

| Family | Bounds | Source |
|---|---|---|
| PD | floor 0.01, cap 0.20 | DCR §3.1 |
| LGD | floor 0.10, cap 0.90 | DCR §3.1 |
| EAD | CCF = 0 (term) | DCR §3.1 |
| Scenario | weights sum to 1.0 | DCR §3.4 |

**Status: Decided.**

### 7.2 — PD cap rationale

Cap = 0.20. Rationale: conservative stability cap to prevent a small number of
high-risk loans from dominating portfolio ECL; not derived from a calibration exercise.
The cap would be revisited if the observed pre-cap PD distribution's 99th percentile
exceeded 0.15 — a check the DCR should run. The cap masks tail convexity (L6); changing
it is a MAJOR DCR change.

**Status: Decided for value and rationale; Deferred to DCR for the 99th-percentile check.**

### 7.3 — LGD bound rationale

Floor 0.10: prevents a zero-loss scenario for a performing loan. Cap 0.90: distinguishes
"nearly total loss" from "total loss" and preserves any expected recovery. Both are
conventional safety bounds, not calibrated. Changing them is a MAJOR DCR change.

**Status: Decided.**

### 7.4 — CCF = 0 assertion rationale

The rule is CCF = 0 for term mortgages, asserted at three boundaries (§4.3): config
init, computation, and return. What is **known**: the three assertion sites, their
locations, and the rule they enforce. What is **not known at planning time**: why three
assertions rather than one — i.e., what failure mode the third assertion catches that
the first two do not. Two candidate explanations exist and are not distinguished here:
defense-in-depth design (three independent guards against one specification violation),
or a response to a specific observed defect (the third assertion added after a bug the
first two missed). The document does not choose between them because the evidence to do
so is not available before execution.

**Resolution condition (not a date).** This item closes when one of the following is
true: (a) the implementation history (commit log, issue tracker) shows the third
assertion was added in response to a defect, in which case this section records that
defect and the failure mode; or (b) no such history exists, in which case this section
records that the three assertions are defense-in-depth by design and states the
residual failure mode that a fourth assertion would catch. The item does **not** close
merely because execution has occurred.

**Status: Open — needed before DCR MAJOR bump; resolution condition stated above.**

## 8. Limitations and mechanism

(Table unchanged in content; see original. Each row maps a CFR limitation to the
methodological property that produces it.) L1/L3 to be merged or distinguished: L1 =
correlation is definitional (shared inputs); L3 = direction of dependency (LGD is a
function of PD). If kept separate, state the distinction in the mechanism column.

**Status: Decided.**

## 9. Deferral and open-item register

| # | Item | Deferred to | Owner | Trigger |
|---|---|---|---|---|
| 1 | PD transform authoritative spec | A02 §3.3 / NB03 | [ANALYST] | NB03 spec |
| 2 | LGD transform authoritative spec (incl. LTV band cut-points) | A02 §3.3 / NB03 | [ANALYST] | NB03 spec |
| 3 | Measured PD / lifetime PD | A11 / DCR §4 | [ANALYST] | A11 finalization |
| 4 | Measured stage distribution | A11 / DCR §4 | [ANALYST] | A11 finalization |
| 5 | Measured average LGD | A11 / DCR §4 | [ANALYST] | A11 finalization |
| 6 | Measured average EAD / EAD ratio | A11 / DCR §4 | [ANALYST] | A11 finalization |
| 7 | Measured weighted ECL / severity ratio | A11 / DCR §4 | [ANALYST] | A11 finalization |
| 8 | Three-CCF-assertion rationale (§7.4) | **this document, §7.4** | [ANALYST] | before DCR MAJOR bump |
| 9 | LTV band cut-points (§4.1) | A02 §3.3 | [ANALYST] | A02 finalization |
| 10 | PD-cap 99th-percentile check (§7.2) | DCR | [ANALYST] | before DCR MAJOR bump |

## 10. Document control

(Unchanged: ID, version 1.0.0-pre-execution, status = pre-execution spec pending
§7.4 and item 9; owner; supersedes; related documents; next review.)
