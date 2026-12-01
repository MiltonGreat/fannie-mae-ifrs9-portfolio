# Decision Criteria Register (A07) — Pre-Execution

| Metadata Field | Value |
| :--- | :--- |
| **Document ID** | `FM-DCR-001` |
| **Version** | `1.0.0-pre-execution` |
| **Freeze timestamp** | *(populated at freeze; the pre-freeze register is this document, the frozen register is a tagged version of it)* |
| **Author / Owner** | *(populated at execution run)* |
| **Project Scope** | IFRS 9 ECL Methodology Demonstration (Public Data) |
| **Artifact Type** | Planning register — pre-registers criteria and thresholds before execution |
| **Regulatory Alignment** | IFRS 9, OSFI E-23, SR 26-2, ECOA *(illustrative alignment; not a compliance certification)* |
| **Cross-Referenced Artifacts** | `FM-PDR-001` (A01), `FM-AS-001` (A02), `MAP-DS-FM-001` (A03), `FM-FDL-001` (A04), `FM-MD-001` (A05), `FM-RVP-001` (A06), `FM-CFR-001`, `MAP-STF-FM-001`, A09 (Discrepancy), A11 (Results), A13 (Interpretation) |

> **Governance & Scope Notice.** This register pre-registers the standard. It defines the
> criteria, not the outcome. It is frozen before any tool runs; a change after freeze
> requires a version bump and disclosure (§2, §7). Measured results and verdicts are
> recorded in A11 and A09; interpretation is in A13.

### Status-line convention

Each substantive section ends with **Decided**, **Deferred to [artifact] — owner: [role]**,
or **Open — decision needed by [milestone]**.

### The disclosure field (this register's central control)

Every criterion records what it **produces** and, where that is not a measurement, the
standard it does not meet. This is what distinguishes a pre-registered criterion that
measures from one that constructs — and it is what makes the staging/SICR disclosure (§3)
a criterion rather than an afterthought.

| `Produces` value | Meaning | Required field |
| :--- | :--- | :--- |
| `Measurement` | The criterion measures the property it names | — |
| `Construction` | The criterion assigns the property by construction; the output is an artifact of the method, not an observation | `Standard not met` — the requirement the construction fails, named explicitly |
| `Mixed` | Partly measured, partly constructed | `Standard not met` for the constructed part |

---

## 1. Criterion catalogue (frozen front door)

The three-column discipline is canonical: **threshold** is the target, **investigate band**
is the range that triggers investigation (WARNING, not failure), and **fail condition** is
the range outside which the criterion fails (ERROR). One value per cell; no unresolved
alternatives.

| ID | Criterion | Threshold | Critical? | Investigate band | Fail condition | Produces | Standard not met (if not Measurement) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| AP-01 | PD calibration | ±0.06 pp (95% CI) | Yes | ±0.08 pp | > ±0.08 pp | Construction | PD is specified, not fitted; the criterion checks the arithmetic, not calibration to observed defaults (L2) |
| AP-02 | LGD benchmark | 40–60% | Yes | 35–65% | outside 30–70% | Construction | LGD is a function of PD; the empirical-loss-severity benchmark does not apply to a constructed LGD (L1, L3) |
| AP-02a | Constructed LGD disclosure | Constructed LGD disclosed as constructed; if empirical LGD used, benchmark to 40–60% | Yes | — | — | Construction | Disclosure criterion: the LGD is constructed and is recorded as such |
| AP-03 | EAD ratio | 60–75% | Yes | 55–80% | outside 50–85% | Mixed | EAD depends on analyst-specified prepayment/curtailment assumptions (L4) |
| AP-04 | ECL ratio of EAD | 1–3% | Yes | 0.8–3.5% | outside 0.5–5% | Construction | ECL is a probability-weighted arithmetic on specified parameters; the ratio is a scale check, not a forecast (L5, L6) |
| AP-05 | Scenario severity | ≥ 1.5× historical | Yes | 1.3–1.5× | < 1.3× | Construction | Scenario weights and multipliers are analyst-specified, not macro-calibrated (L9) |
| AP-06 | Segment monotonicity | Monotone | No | — | — | Measurement | — |
| AP-07 | Stage 2 construction disclosure | Stage 2 population disclosed as a construction; the unrebutted 30-DPD backstop disclosed; the standard not met named | No | — | — | Construction | Stage 2 is the top-decile proxy, not observed SICR. The 30-DPD backstop is applied without a rebuttal mechanism because the data does not support one. s.5.5.9 is not satisfied |
| AP-08 | Fair lending | Pass or documented | No | — | — | Construction | Fairness testing is geographic-proxy only; no direct protected attributes (L7) |
| AP-09 | Reproducibility | Within tolerance | No | — | — | Measurement | — |
| AP-10 | Documentation | 100% decisions | No | — | — | Measurement | — |

**Thresholds adopted from Source A** where Sources A and B conflicted (AP-02, AP-03,
AP-04). The adopted value is Source A's; Source B's values are retired and recorded in §7.2.
The wider fail band (Source A) is adopted to reduce false failures on a young portfolio; it
may be tightened by MINOR version bump with disclosure.

**Status: Decided for the criterion set, thresholds, and disclosure fields.**

---

## 2. Freeze and anti-gaming provision

The register is frozen before any tool runs. The freeze timestamp is recorded in the
metadata block. The pre-freeze register is this document; the frozen register is a tagged
version of it.

**Anti-gaming rule.** The register is frozen before any tool runs. Any change to a
criterion after freeze requires a version bump and disclosure. The change must be reported
alongside the original criterion:
1. A criterion may not be changed after freeze without a version bump.
2. The change must be disclosed alongside the original criterion — the original is not
   erased.
3. The register must show both the pre-freeze criterion and the post-freeze change.

**Why it exists.** A post-hoc benchmark reclassification cannot distinguish a true standard
from a tuned one. Freezing the criteria before inspection is what makes a failure
meaningful. A register that reports a failure as a failure is a contract; a register that
reclassifies the benchmark is a document. §3 is the worked example.

**Status: Decided.**

---

## 3. Worked example — the disclosure mechanism (AP-02 and AP-07)

### 3.1 — AP-02: reporting a failure as a failure

The worked example illustrates the disclosure mechanism, not this run's verdict. **Historical
example (clearly marked):** an earlier LGD benchmark of 40–60%, drawn from empirical loss
severity on U.S. mortgage books, was applied to a *constructed* LGD that is a function of
PD. The measured constructed LGD fell outside the benchmark. The correct disclosure:

> AP-02 (v1.0): LGD benchmark 40–60%. The benchmark was drawn from empirical loss severity
> on U.S. mortgage books and does not apply to a constructed LGD that is a function of PD.
> The benchmark is **retained** as the original criterion. The failure is reported as a
> failure, not reclassified. v1.1 adds AP-02a (constructed-LGD disclosure).

The earlier draft reported the failure and then called the benchmark "inappropriate" —
post-hoc rationalization. The revised entry reports the criterion as failed, bumps the
version, discloses why the benchmark does not apply *alongside* the original criterion, and
retains the original. **The original is not erased.**

### 3.2 — AP-07: disclosing a construction as a construction

AP-07 is the register's staging/SICR disclosure criterion, and it is the model for the
`Produces: Construction` field. It states, before the stage distribution is computed:

> The Stage 2 population is a construction, not a measurement. The Stage 2 share does not
> mean that share of the portfolio experienced a significant increase in credit risk. It
> means the top-decile proxy assigned that share of loans to Stage 2. The 30-DPD backstop
> is applied without a rebuttal mechanism because the data does not support one. This
> framework does not satisfy s.5.5.9. It documents why it cannot, and it labels the proxy
> as a proxy. That is the correct governance response to an impossible requirement — but it
> is not compliance, and the word "compliant" must not be used.

**What this demonstrates.** A pre-registered criterion that produces a construction is
still a valid criterion — but only if the construction is disclosed and the standard not
met is named. AP-07 is the worked example of that discipline, as §3.1 is the worked example
of reporting a failure as a failure.

**Status: Decided (worked examples carried; measured values deferred to A11 / A09).**

---

## 4. Results against criteria (planning posture)

This register records the *planned measured-value locations*, not run verdicts. No measured
value or verdict appears here; the AP-02 discrepancy between two prior sources is tracked in
A09 and is not a register row.

| ID | Measured value source | This-run status |
| :--- | :--- | :--- |
| AP-01 | A11 / `MAP-STF-FM-001` | Deferred to A11 |
| AP-02 | A11 / DCR §4 | Deferred to A11 (see A09 for the source discrepancy) |
| AP-02a | A11 / A13 | Deferred to A11 |
| AP-03 | A11 / DCR §4 | Deferred to A11 |
| AP-04 | A11 / DCR §4 | Deferred to A11 |
| AP-05 | A11 / DCR §4 | Deferred to A11 |
| AP-06 | A11 | Deferred to A11 |
| AP-07 | A11 / DCR §4 | Deferred to A11 |
| AP-08 | A11 / NB04 | Deferred to A11 |
| AP-09 | A10 / reproducibility record | Deferred to A10 |
| AP-10 | A13 | Deferred to A13 |

**Status: Deferred to A11 / A09 / A10 / A13 for all measured values.**

---

## 5. Guard design — interpretation of the three-column discipline

The threshold table is stated once, in §1. This section states what WARNING and ERROR mean
for action, and the rule that binds guard behaviour to register entries.

| Verdict | Meaning | Action |
| :--- | :--- | :--- |
| PASS | Within threshold | No action |
| OUTSIDE THRESHOLD | Within investigate band but outside threshold | Document; investigate (WARNING) |
| FAILED | Outside fail condition | Document; escalate (ERROR); version-bump disclosure if reclassified |

**Critical rule.** Guards fire on thresholds, not on analyst judgment. A threshold change is
a register change (§7), not a code change. A guard that fires without a corresponding
register entry is a code bug; a register entry that does not fire is a data finding.

**Status: Decided.**

---

## 6. Verdict record

No verdicts are recorded in this artifact. Verdicts are recorded in A11. The worked
examples in §3 are historical illustrations of the disclosure mechanism, not this run's
verdicts.

**Status: Decided.**

---

## 7. Change control and versioning

### 7.1 — Change control rules

| Change type | Version bump | Requires | Example |
| :--- | :--- | :--- | :--- |
| Parameter bound change | MAJOR | Methodology Owner approval; full re-run | PD cap 0.20 → 0.25 |
| Register guard threshold change | MAJOR | Methodology Owner approval; re-run + disclosure | AP-03 fail condition |
| Scenario weight change | MAJOR | Methodology Owner approval; re-run | Baseline 45% → 50% |
| Adding a new criterion | MINOR | Validator approval; documented | Adding AP-06 |
| Clarifying wording | PATCH | No approval; documented | Typo fix |
| Structural reorganization (no threshold change) | MINOR | No approval; documented | Section reorder |

Any change that affects a parameter or a guard's behaviour is a MAJOR bump; parameters are
frozen in code, so a MAJOR bump requires a full re-run.

### 7.2 — Version history

| Version | Date | Change | Type |
| :--- | :--- | :--- | :--- |
| `1.0.0-pre-execution` | *(populated at freeze)* | Register synthesized from Source A + Source B; Source A thresholds adopted (AP-02/03/04); disclosure field added; worked examples abstracted | — |
| *(v1.0 → v1.1 AP-02 disclosure — historical)* | — | AP-02 reported FAILED against the retained benchmark; AP-02a added | MINOR (disclosure) |

**Status: Decided.**

---

## 8. Authority and approval

| Change | Proposer | Approver | Rationale required |
| :--- | :--- | :--- | :--- |
| PD/LGD bounds | IFRS 9 Modeler | Methodology Owner | Yes |
| Register guard thresholds | Modeler | Methodology Owner | Yes |
| Scenario weights | Modeler | Methodology Owner | Yes |
| New criterion | Validator | Methodology Owner | Yes |
| New parameter | Modeler | Methodology Owner | Yes |

The Methodology Owner is the sole authority for register changes. The freeze is valid only
if the freeze timestamp is populated before execution.

**Status: Decided.**

---

## 9. Completeness and coverage check (self-assessment)

Per criterion: defined, disclosure field populated, measured this run, verdict recorded.

| ID | Defined? | Produces populated? | Standard not met (if Construction)? | Measured? | Verdict? | Open item |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| AP-01 | Yes | Construction | Yes | Deferred to A11 | Deferred | — |
| AP-02 | Yes | Construction | Yes | Deferred to A11 | Deferred | A09 (source discrepancy) |
| AP-02a | Yes | Construction | Yes | Deferred to A11 | Deferred | — |
| AP-03 | Yes | Mixed | Yes | Deferred to A11 | Deferred | — |
| AP-04 | Yes | Construction | Yes | Deferred to A11 | Deferred | — |
| AP-05 | Yes | Construction | Yes | Deferred to A11 | Deferred | — |
| AP-06 | Yes | Measurement | n/a | Deferred to A11 | Deferred | — |
| AP-07 | Yes | Construction | Yes | Deferred to A11 | Deferred | — |
| AP-08 | Yes | Construction | Yes | Deferred to A11 | Deferred | — |
| AP-09 | Yes | Measurement | n/a | Deferred to A10 | Deferred | — |
| AP-10 | Yes | Measurement | n/a | Deferred to A13 | Deferred | — |

**Register-level open items:** (i) freeze timestamp populated at freeze; (ii) AP-02 source
discrepancy tracked in A09. No threshold conflicts remain.

**Status: Decided for completeness; Open only for the freeze timestamp (populated at freeze)
and A09.**

---

## 10. Provenance appendix — retired cross-project comparison

An earlier source contained comparison paragraphs with a Lending Club register (different
criterion families; unrelated numbering). Retained as provenance, not part of the contract:
the Lending Club register is organized around model-performance criteria; this register is
organized around parameter defensibility and guard behaviour. The two numbering schemes are
unrelated; AP-02 here is not AP-02 there.

**Status: Decided (appendix; not part of the frozen criterion set).**

---

## 11. Document control

| Field | Value |
| :--- | :--- |
| **Document ID** | `FM-DCR-001` |
| **Version** | `1.0.0-pre-execution` |
| **Status** | Pre-execution register. Frozen at the timestamp recorded in metadata; measured values in A11 / A09 / A13. |
| **Owner** | *(populated at execution run)* |
| **Supersedes** | Source A and Source B, merged; Source B thresholds retired per §7.2 |
| **Related documents** | A01, A02, A03, A04, A05, A06, CFR, A09, A11, A13 |
| **Next review** | At freeze, or upon closure of the A09 discrepancy |
