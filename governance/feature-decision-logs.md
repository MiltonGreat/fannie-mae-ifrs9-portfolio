# Feature Decision Log (A04) — Pre-Execution

| Metadata Field | Value |
| :--- | :--- |
| **Document ID** | `FM-FDL-001` |
| **Version** | `1.0.0-pre-execution` |
| **Run ID / Timestamp** | *(populated only when reviewed against an execution artifact)* |
| **Author / Owner** | *(populated at execution run)* |
| **Project Scope** | IFRS 9 Expected Credit Loss (ECL) Methodology Demonstration (Public Data) |
| **Artifact Type** | Planning log — records feature decisions to be built |
| **Regulatory Alignment** | IFRS 9, OSFI E-23, SR 26-2, ECOA *(illustrative alignment; not a compliance certification)* |
| **Cross-Referenced Artifacts** | `FM-PDR-001` (A01), `FM-AS-001` (A02), `MAP-DS-FM-001` (A03), A05 (Methodology), `FM-DCR-001` (A07), `FM-CFR-001`, `feature_inventory.csv` |

> **Governance & Scope Notice.** This log records the feature decisions for the ECL
> demonstration: inclusion/exclusion, transforms, proxies and their gaps, business
> meaning, stability, and fairness. It records *what the analyst intends to build and
> why*, and marks every decision that is deferred to a named artifact and owner. It is
> not a run record; measured values belong to the execution artifacts.

### Status-line convention

Each substantive section ends with one of:
- **Decided** — the decision is made and recorded here.
- **Deferred to [artifact] — owner: [role]** — intentionally not decided here.
- **Open — decision needed by [milestone]** — no decision exists yet.

### The leakage test this log applies

For every feature, the log answers: **is the feature available at the moment of the
decision the analysis supports?** A feature that becomes available only *after* the
decision is leakage, however strong its correlation. This test is applied per feature in
§1.1–§1.3. A feature excluded for redundancy (collinearity) is recorded distinctly from a
feature excluded for temporal leakage; the two are different failures.

### The frozen leakage list (`KNOWN_LEAKAGE`)

The authoritative `KNOWN_LEAKAGE` column enumeration is maintained **in this document**
(§1.3) and consumed by `FM-FDL-001` / NB01 Phase 5. A03 §7.1 references this list; it does
not duplicate it. Freezing the list here, before inspection, is what makes exclusions
rule-driven rather than tuned to observed metrics (§7.2 of this log).

---

## 1. Which features are included, and which are excluded?

### 1.1 Named exclusions — redundancy (decided)

These features are excluded because they carry no independent information relative to an
included feature. This is a **collinearity** exclusion, not a leakage exclusion.

| Feature | Decision | Rationale | Availability |
| :--- | :--- | :--- | :--- |
| `risk_fico` | EXCLUDE | Monotone transform of `FICO_BOR`; carries no independent information | Origination (redundant, not post-decision) |
| `risk_ltv` | EXCLUDE | Monotone transform of `ORG_LTV`; carries no independent information | Origination (redundant, not post-decision) |
| `pd_estimate` | EXCLUDE from predictor matrix | Constructed from FICO/LTV/DTI/AGE; collinear with included features | Construction-time (collinear, not post-decision) |

> Note: `pd_estimate` is a constructed ECL input per A02 §3.3; exclusion here is from the
> *predictor feature matrix only*, not from the ECL computation.

### 1.2 Named exclusions — target-derived (decided)

These features are excluded because they are deterministic transforms of the target; using
them would produce tautological discrimination.

| Feature | Decision | Rationale | Availability |
| :--- | :--- | :--- | :--- |
| `delinquency_state` | EXCLUDE as predictor | Deterministic transform of the target; tautological | Target-derived (post-decision) |
| `default_flag` | EXCLUDE | Target transform; excluded from the feature matrix per A02 §3.4 | Target-derived (post-decision) |

### 1.3 Post-origination fields — evaluated and excluded (`KNOWN_LEAKAGE`)

**This is the authoritative `KNOWN_LEAKAGE` list.** Every column here becomes available
only *after* origination — i.e., after the point at which the origination-time decision
the analysis informs was made. Using any of them in a point-in-time feature matrix is
temporal leakage. The list is frozen before data inspection; additions require explicit
governance approval and a version bump.

| Category | Example columns | Why it leaks |
| :--- | :--- | :--- |
| Delinquency-status fields | `CUR_*` delinquency status, `DPD_*`, `MTH_SINCE_LST_DPD` | Observed *after* origination; reflect post-decision performance |
| UPB / balance history | `CUR_UBP`, `UBP_*`, `MTH_SINCE_LAST_UPB_INC` | Post-origination balance evolution |
| Servicing / modification flags | `MOD_FLAG`, `SER_FLAG` | Post-origination events |
| Target transforms | `TARGET`, `DPD_INT`, `delinquency_state`, `delinquency_label`, `ifrs9_stage`, `default_flag` | Derived from the target; leakage by construction |

> *(populated at execution)* The full column-by-column `KNOWN_LEAKAGE` enumeration is
> confirmed against `train4.csv` at NB01 Phase 5 and its content hash recorded. The
> categories and the rule are frozen here; the column-level confirmation is an execution
> output.

### 1.4 Included inputs (enumerated as verifiable from A01–A03)

⚠ **Incomplete by design.** The table below lists the features verifiable from A02 §3.2.
The complete set is the `INCLUDE` decisions in `feature_inventory.csv` (A03 §6.1). Any
`INCLUDE` feature not appearing here is added before this section is complete.

| Feature | Role (A02 §3.2) | Transform (pointer) | Available at decision time? |
| :--- | :--- | :--- | :--- |
| `FICO_BOR` | PD input; LGD covariate | `t_fico` — A02 §3.3 / A05 §3.1 | **Y** (origination) |
| `ORG_LTV` | PD input; LGD covariate | `t_ltv` — A02 §3.3 / A05 §3.1 | **Y** (origination) |
| `DTI` | PD input | `t_dti` — A02 §3.3 / A05 §3.1 | **Y** (origination) |
| `AGE` | PD input; LGD covariate | `t_age` — A02 §3.3 / A05 §3.1 | **Y** (origination; seasoning) |
| `ORG_UPB` | EAD input | EAD factor — A05 §4.2 | **Y** (origination) |
| `ORG_CLTV` | LGD covariate | LGD adj — A05 §4.1 | **Y** (origination) |
| `PROP_TYPE` | LGD covariate | LGD adj — A05 §4.1 | **Y** (origination) |
| `OCCU_STAT` | Possible signal | *(to be specified in A02 §3.3)* | **Y** (origination) |

**Inclusion rule (planning).** A feature is included if and only if:
(i) `feature_inventory.csv` records an `INCLUDE` decision;
(ii) it does not match `KNOWN_LEAKAGE` (§1.3);
(iii) it passes the NB01 Phase 5 leakage scan without an unresolved flag routed to A04; and
(iv) **it is available at or before the decision point it informs** (§1.5).

**Status: Decided for the named exclusions (§1.1–§1.3); Deferred to `feature_inventory.csv` / NB01 — owner: [ANALYST: role] for the complete included-feature enumeration (§1.4).**

### 1.5 The decision point (what "available at decision time" means here)

The analysis supports the decisions named in A01 §2 (D1–D3, D5). The earliest of these is
a quarterly allowance decision made *at a reporting date*, using information available at
that date. "Available at decision time" therefore means **available at or before the
reporting date**, not "available anywhere in the tape." A feature that is populated only
after the reporting date is leakage for that decision, regardless of its predictive
strength. This is the test applied in the `Available at decision time?` column above.

**Status: Decided.**

---

## 2. How is each feature transformed?

Per-feature transform specification is owned by A02 §3.3 and NB03. §1.4 names the
transform per feature (a pointer); the authoritative specification lives in A02 §3.3.
This log records *that* transforms are owned there; it does not duplicate the detail.

Constructed parameters (`pd_estimate`, `lgd_final`, `ead_final`) are specified in A02 §3.3
and A05 §§3–4, not here.

**Status: Deferred to A02 §3.3 / NB03 — owner: [ANALYST: role].**

---

## 3. Which features are proxies, and what gap do they introduce?

| Proxy | Intended concept | Gap introduced | Mitigation |
| :--- | :--- | :--- | :--- |
| Default (target-derived) | A credit event resulting in loss | **Target construction unverified (L12):** whether `TARGET` is a loan-month delinquency flag or a loan-level default flag is unresolved; the 16+ day framing in A01/A05 is provisional pending L12 | Documented as L12 in `FM-CFR-001`; target framing owned by A01 §5 / A02 §1 |
| Forbearance / modification / short sale (not captured) | Full credit-event spectrum | These resolution paths are not distinguished by the target | Documented as a limitation; industry standard |
| `delinquency_state` (Stage 3 driver) | IFRS 9 Stage 3 / credit-impaired proxy | Stage 3 is a construction, not observed IFRS 9 Stage 3 (C6) | Documented as C6 / L2 in `FM-CFR-001` |
| Top-decile SICR proxy (Stage 2 driver) | IFRS 9 Stage 2 SICR | Stage 2 is SICR-by-construction, not observed credit deterioration (L2) | Documented as L2; mechanism in A05 §5.1 |

**On the threshold.** This log does not restate the target threshold. The framing is owned
by A01 §5 / A02 §1; the *uncertainty* about the target's construction is L12 and is
recorded here because it changes what the proxy means. Read the threshold from A01 §5,
and read it as provisional until L12 closes.

**Status: Decided for the proxy list and gaps; Deferred to A01 §5 / A02 §1 — owner: [ANALYST: role] for the target framing.**

---

## 4. Why does each feature matter (business meaning)?

> Each feature receives a one-line intended business meaning. These are analyst judgments;
> the log records the decision to assign a meaning per feature, not the wording. Replace
> each `[ANALYST: intended meaning]` before this section is complete.

| Feature | Intended business meaning | Status |
| :--- | :--- | :--- |
| `FICO_BOR` | `[ANALYST: intended meaning]` | Deferred to A02 / NB02 |
| `ORG_LTV` | `[ANALYST: intended meaning]` | Deferred to A02 / NB02 |
| `DTI` | `[ANALYST: intended meaning]` | Deferred to A02 / NB02 |
| `AGE` | `[ANALYST: intended meaning]` | Deferred to A02 / NB02 |
| `ORG_UPB` | `[ANALYST: intended meaning]` | Deferred to A02 / NB02 |
| `ORG_CLTV` | `[ANALYST: intended meaning]` | Deferred to A02 / NB02 |
| `PROP_TYPE` | `[ANALYST: intended meaning]` | Deferred to A02 / NB02 |
| `OCCU_STAT` | `[ANALYST: intended meaning]` | Deferred to A02 / NB02 |

**Status: Deferred to A02 / NB02 — owner: [ANALYST: role].**

---

## 5. How stable is each feature?

> This section plans the stability evidence to be produced; it does not record measured
> stability (that belongs to A11 / execution artifacts).

| Evidence | What it will show | Planned location | Status |
| :--- | :--- | :--- | :--- |
| Feature distributions by vintage | Whether feature mix shifts across origination years | NB02 (EDA) | Deferred to NB02 |
| Feature distributions by segment (FICO band, LTV band) | Whether feature behavior is stable across risk segments | NB02 (EDA) | Deferred to NB02 |
| Temporal stability of feature–target relationship | Whether univariate signal is stable over time | NB02 / NB03 | Deferred to NB02/NB03 |

**Separate open item (not evidence):** *which* features the stability evidence covers —
the **populated-feature stability set** — is a decision, not evidence. It is **Open —
decision needed by NB02 kickoff**, and is tracked in §7 row 5.

**Status: Deferred to NB02 — owner: [ANALYST: role] for the planned evidence; Open — decision needed by NB02 kickoff for the populated-feature stability set.**

---

## 6. What fairness implications does each feature carry?

> All fairness testing here is proxy-based; the public data contains no direct
> protected-class attributes (A03 §10.1). Geographic proxies are not protected classes.
> Per-feature implications are enumerated; testing plans are deferred to A06 / NB04.

| Feature | Fairness implication | Testing plan | Status |
| :--- | :--- | :--- | :--- |
| `FICO_BOR` | Documented to correlate with race/ethnicity through historical inequities (mechanism to be recorded in A06); indirect disparate-impact risk | Proxy-based fair-lending test | Deferred to A06 / NB04 |
| `ORG_LTV` | May correlate with geography and borrower demographics; indirect disparate-impact risk | Proxy-based disparate-impact check | Deferred to A06 / NB04 |
| `DTI` | May correlate with borrower demographics; indirect disparate-impact risk | Proxy-based disparate-impact check | Deferred to A06 / NB04 |
| `AGE` | Seasoning-linked; may correlate with vintage/geography | Proxy-based disparate-impact check | Deferred to A06 / NB04 |
| `ORG_UPB` | Loan-size-linked; may correlate with geography | Proxy-based disparate-impact check | Deferred to A06 / NB04 |
| `ORG_CLTV` | Combined leverage; may correlate with geography | Proxy-based disparate-impact check | Deferred to A06 / NB04 |
| `PROP_TYPE` | Property-type-linked; may correlate with geography/borrower demographics | Proxy-based disparate-impact check | Deferred to A06 / NB04 |
| `OCCU_STAT` | Occupancy-linked; may correlate with borrower demographics | Proxy-based disparate-impact check | Deferred to A06 / NB04 |

**Scope caveat.** No direct protected-class testing is possible on this dataset (L7).
Geographic proxies (`PROP_STATE`, `MSA`, `ZIP`) are used solely as exploratory fairness
proxies (A03 §10.1) and are not treated as protected classes.

**Status: Decided that all fairness testing is proxy-based and per-feature; Deferred to A06 / NB04 — owner: [ANALYST: role] for the per-feature testing plan.**

---

## 7. Deferral and open-item register

| # | Item | Deferred to | Owner | Trigger |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Complete included-feature enumeration (§1.4) | `feature_inventory.csv` / NB01 | [ANALYST] | NB01 Phase 6 |
| 2 | Per-feature transform detail (§2) | A02 §3.3 / NB03 | [ANALYST] | NB03 spec |
| 3 | Target-proxy framing/threshold (§3) | A01 §5 / A02 §1 | [ANALYST] | A01/A02 finalization |
| 4 | Per-feature business meaning (§4) | A02 / NB02 | [ANALYST] | NB02 EDA |
| 5 | Populated-feature stability set (§5) | NB02 | [ANALYST] | NB02 kickoff |
| 6 | Per-feature stability evidence (§5) | NB02 | [ANALYST] | NB02 kickoff |
| 7 | Column-level `KNOWN_LEAKAGE` confirmation against `train4.csv` (§1.3) | NB01 Phase 5 | [ANALYST] | NB01 Phase 5 |
| 8 | Per-feature fairness testing plan (§6) | A06 / NB04 | [ANALYST] | A06 / NB04 |

---

## 8. Document control

| Field | Value |
| :--- | :--- |
| **Document ID** | `FM-FDL-001` |
| **Version** | `1.0.0-pre-execution` |
| **Status** | Pre-execution log. All measured values / column confirmations are outputs of these rules and appear in NB01 / DCR §4 / A11. |
| **Owner** | *(populated at execution run)* |
| **Supersedes** | `0.1.0-draft` |
| **Related documents** | `FM-PDR-001` (A01), `FM-AS-001` (A02), `MAP-DS-FM-001` (A03), A05, `FM-DCR-001` (A07), `FM-CFR-001`, `feature_inventory.csv` |
| **Next review** | Upon completion of NB01 Phase 6, or next version bump |
