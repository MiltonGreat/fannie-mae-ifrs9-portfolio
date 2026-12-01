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

## 3.1 — PD construction

### Step 1 — feature terms

Each feature is mapped to a common scale, higher = riskier:

```text
t_fico = clip((720 - FICO_BOR) / 200, 0, 1)    # 0 at FICO 720, 1 at FICO 520 and below
t_ltv  = clip((ORG_LTV - 60) / 40,   0, 1)     # 0 at LTV 60,  1 at LTV 100 and above
t_dti  = clip(DTI / 50,              0, 1)     # 0 at DTI 0,   1 at DTI 50 and above
t_age  = clip(AGE / 36,              0, 1)     # 0 at AGE 0m,  1 at AGE 36m and above
```

Each term is clipped to [0, 1] *before* weighting, so out-of-range inputs cannot
propagate. All four terms share direction (higher = riskier) and scale ([0, 1]), which
makes the weighted sum in Step 2 coherent. The pivots (720, 60, 50, 36) and scale
widths (200, 40, 50, 36) are analyst-specified and recorded here; they are not fitted.

### Step 2 — weighted risk score

Weights sum to 1.0; this is required and checked at initialization.

```text
risk_raw = 0.40*t_fico + 0.30*t_ltv + 0.20*t_dti + 0.10*t_age    # domain [0, 1]
```

The weights sum to 1.0, so `risk_raw` stays on [0, 1] without further normalization —
each term is on [0, 1] and the weights are a convex combination. Weights are
analyst-specified on credit-risk theory (FICO strongest, LTV second, DTI and AGE weaker);
they are not fitted. A production model would estimate them by logistic regression
against the default target.

### Step 3 — PD

```text
pd_estimate = clip(0.01 + 0.09 * risk_raw, 0.01, 0.20)
```

The linear map takes `risk_raw` in [0, 1] to [0.01, 0.10] before the clip; the upper
clip at 0.20 is therefore not reachable by the linear map alone and is retained as a
safety bound for any future change to the weights or pivots. The floor (0.01) and cap
(0.20) are the PD bounds recorded in §7.1; the cap's rationale is in §7.2 and its
masking of tail convexity is L6.

**Reproducibility.** `pd_estimate` is a function of the loan's own features only. No
sample maximum, sample quantile, or population statistic enters the computation, so the
same loan receives the same PD in any sample and any run. This is a deliberate change
from earlier drafts that normalized by `max(risk_score)`; that construction made PD a
function of the population and violated the reproducibility standard.

**Status: Decided for the formula as recorded here; Deferred to A02 §3.3 / NB03 —
owner: [ANALYST: role] for the authoritative transform specification.**

---

### 3.2 — Lifetime PD

For Stage 2 and Stage 3 loans, the lifetime PD is:

```text
lifetime_pd = clip(1 - (1 - pd_estimate)^30, 0.0001, 0.20)
```

The exponent (30) is analyst-specified as a demonstration horizon — it represents 30
annual periods and is not derived from individual loan maturity. The composition
`1 - (1 - pd)^n` is the cumulative-probability form: the probability of at least one
default across `n` independent periods each with per-period probability `pd_estimate`.
The independence assumption is a methodological choice and is not verified; it is part
of L2.

The floor (0.0001) and cap (0.20) apply after the composition. When the 20% cap fires,
the pre-cap value is disclosed as L6 in FM-CFR-001. Measured pre-cap and post-cap
lifetime PD are recorded in A11 / DCR §4, not here. This lifetime PD is the input to
the stage-multiplier step in §5.1; the multiplier is applied on top of it, not instead
of it.

**Status: Decided.**

---

### 3.3 — Stage allocation

- **Stage 3:** `default == 1`. Conditional on PDR L12: this rule holds only if TARGET
  is a loan-level default flag. If L12 resolves to loan-month delinquency, Stage 3 is
  redefined and this section is revised before execution.
- **Stage 2:** top decile of non-Stage-3 loans by `pd_estimate` (SICR-by-construction — L2).
- **Stage 1:** all other loans.

The Stage 2 mechanism is the methodology's most important interpretive point. A reader
must not read the Stage 2 fraction as "share of the portfolio with a significant increase
in credit risk." It means "the top-decile proxy assigns that share to Stage 2." Measured
fractions are recorded in A11 / DCR §4.

**Status: Decided for the mechanism, conditional on L12; Deferred to A11 / DCR §4 for
measured fractions.**

---

## 4. LGD and EAD construction

### 4.1 — LGD

Per-loan LGD is a base rate plus additive adjustments, then clipped:

```text
lgd_raw   = 0.45 + age_adj + ltv_adj + prop_adj
lgd_final = clip(lgd_raw, 0.10, 0.90)
```

| Adjustment | Values |
|---|---|
| Age (months) | +0.10 (0–12), +0.05 (12–24), 0.00 (24–36), −0.05 (36–60), −0.10 (60–120), −0.15 (120+) |
| LTV band | −0.10 (Low), 0.00 (Medium), +0.15 (High) |
| Property type | SF −0.05, PU 0.00, CO +0.10, MH +0.20, CP +0.15 |
| Floor / cap | 0.10 / 0.90 |

**Order of operations.** All three adjustments are summed to the base first, then the
clip is applied once to the sum. Adjustments are not clipped individually; a loan with
age and property adjustments in the same direction can move `lgd_raw` outside [0.10, 0.90]
before the final clip.

**LTV band cut-points are not defined here.** The Low/Medium/High thresholds must be
specified in A02 §3.3 before this section is reproducible — a second analyst cannot
compute `ltv_adj` without them. Deferral item 9. Assumed until then: Low ≤ 60, Medium
60–80, High > 80, to be confirmed in A02 §3.3. LTV bands are computed on `ORG_LTV`
directly, not on the §3.1 transform.

**Age band boundaries** are closed on the left and open on the right (0–12 means [0, 12)),
consistent with the `AGE` unit of months used in §3.1 and §4.2.

Values are analyst-specified; a production implementation would fit the adjustments
against observed recovery data. The shared age and LTV inputs are what make LGD a
function of PD (L1, L3). Measured average LGD is recorded in A11 / DCR §4, not here.

**Status: Decided for construction; Deferred to A02 §3.3 / NB03 for the LTV band
cut-points and authoritative transform; Deferred to A11 / DCR §4 for measured values.**

---

### 4.2 — EAD

Per-loan EAD adjusts original UPB for expected prepayment and curtailment:

```text
prepayment_factor  = clip(1 - 0.08 * (AGE/12), 0.5, 1.0)
curtailment_factor = clip(1 - 0.02 * (AGE/12), 0.7, 1.0)
ead_final          = ORG_UPB * prepayment_factor * curtailment_factor
ccf                = 0.0    # term mortgages; asserted at three boundaries (see 4.3)
```

**Units and order.** `AGE` is in months throughout (§3.1, §4.1, §4.2); `AGE/12` converts
to years. Both factors are computed independently, each clipped to its stated band, then
multiplied against `ORG_UPB`. There is no intermediate clipping of `ead_final`; the
product of factors in [0.5, 1.0] and [0.7, 1.0] is in [0.35, 1.0], so EAD never exceeds
original UPB and never falls below 35% of it.

**Direction check.** Both factors decrease with age, so a seasoned loan carries lower EAD
than a new one of the same original UPB. This is intended behavior.

The 8% annual prepayment rate and 2% annual curtailment rate are historical averages, not
calibrated to this portfolio (L4). Measured average EAD and EAD ratio are recorded in
A11 / DCR §4, not here.

**Status: Decided for construction; Deferred to A11 / DCR §4 for measured values.**
