# Data Specification (A03) — Pre-Execution

| Metadata Field | Value |
| :--- | :--- |
| **Document ID** | `MAP-DS-FM-001` |
| **Version** | `1.0.0-pre-execution` |
| **Run ID / Timestamp** | *(populated at execution run)* |
| **Author / Owner** | *(populated at execution run)* |
| **Project Scope** | IFRS 9 Expected Credit Loss (ECL) Methodology Demonstration (Public Data) |
| **Regulatory Alignment** | IFRS 9, OSFI E-23 (§4.2 data quality & lineage), SR 26-2, ECOA *(illustrative alignment; not a compliance certification)* |
| **Cross-Referenced Artifacts** | `FM-PDR-001` (A01), `FM-AS-001` (A02), `FM-FDL-001` (A04), `FM-DCR-001` (A07), `FM-CFR-001` |

> **Governance & Scope Notice.** This document specifies data provenance, sampling,
> missingness handling, leakage prevention, quality metrics, and fitness-for-purpose
> boundaries for the ECL demonstration on public Fannie Mae data. Every value in this
> document is either a *rule* (a specification) or a *pre-registered expectation* (a value
> to be checked, not asserted). No observed run output appears here.

---

## 1. Where does the data come from?

| Field | Value |
| :--- | :--- |
| **Source name** | Fannie Mae Single-Family Loan Performance Data |
| **Publisher** | Federal National Mortgage Association (Fannie Mae) |
| **Access method** | Public download; distributed here via the Kaggle derivative archive |
| **Format** | ZIP archive containing CSV files (`Fannie Mae.zip` → `train4.csv`) |
| **Total rows available** | `1,672,822` *(to be confirmed at load against the raw file)* |
| **Total columns available** | `133` *(to be confirmed at load against the raw header)* |
| **Temporal coverage** | Vintage years `2021–2023` *(pre-registered expectation; to be confirmed against `YEARMONTH` / origination range at load)* |
| **Licence** | Public dataset; terms permit analytical use *(confirm exact Fannie Mae / Kaggle distribution terms before external distribution)* |

### 1.1 Target provenance (read before relying on any TARGET-derived count)

`TARGET` and `DPD_INT` are *Kaggle-derivative* columns. Their construction from Fannie
Mae's raw Current Loan Delinquency Status and Zero Balance Code is **not documented in
the pipeline** and has **not been verified** (PDR L12). Until L12 is closed:

- `TARGET` is treated as a binary flag of **unknown construction** (loan-month
  delinquency vs. loan-level default vs. hybrid).
- Any count, rate, or ratio derived from `TARGET` inherits this caveat and is not
  decision-grade.
- The pipeline records this condition in `FM-CFR-001` and re-checks it before execution.

### 1.2 Unit of analysis (read before relying on any portfolio-level figure)

The Fannie Mae source tape is a **loan-month panel**: each row is a loan's status in a
reporting month, not one loan. Whether `train4.csv` preserves that structure is
**unverified** (PDR L11). The pipeline will:

- Treat each row as one *observation* (default assumption), and
- Record, at load, whether `ID` repeats across rows — if it does, the 100,000-row sample
  is 100,000 loan-month observations, not 100,000 distinct loans, and all portfolio-level
  figures will be recomputed on a loan-level basis before any is reported.

Until this check is recorded, no portfolio count or dollar total in any artifact is
decision-grade. This is PDR L11 / CFR.

## 2. How does it get from source to analysis?

### 2.1 Source publication

| Field | Value |
| :--- | :--- |
| **Dataset name** | Fannie Mae Single-Family Loan Performance |
| **Publisher** | Fannie Mae |
| **Publication form** | Public data tape |
| **Original file** | `Fannie Mae.zip` → `train4.csv` |
| **Row count** | `1,672,822` *(confirmed at load)* |
| **Column count** | `133` *(confirmed at load; header check recorded in NB01 raw-load log)* |
| **Vintage coverage** | `2021–2023` *(confirmed at load from `YEARMONTH` min/max)* |
| **License / terms** | Public; analytical use *(confirm exact terms)* |

**What is verified vs. what is not.** The *file header* (column names and count) will be
verified at load. The *derivation* of each column — how the Kaggle derivative built
`DPD_INT` and `TARGET` from raw Fannie Mae fields — is not recorded in the pipeline. This
distinction is limitation **D1** (§9.2) and **L12** (§9.1).

### 2.2 Sampling

| Field | Value |
| :--- | :--- |
| **Sample size** | `100,000` rows |
| **Sampling method** | Simple random sample, unstratified, without replacement |
| **Random seed** | `42` (project-wide; `AS-PR004` §8) |
| **Sampling fraction** | `100,000 / 1,672,822` = `5.98%` |
| **Reproducibility check** | Same seed + same source file → same sample. The sample's content hash is the check. |

**Note on sampling (L11).** Row-level sampling on a loan-month panel samples loan-month
observations, not distinct loans, unless deduplicated upstream. The pipeline records
whether `ID` repeats (§1.2). The *sample-quality check* is a **pre-registered
expectation**: the sample's target rate is expected near the population rate (on the order
of ~1%), to be confirmed at execution — not asserted here.

### 2.3 Load path

The sample loads in **NB01 Phase 2** via a two-location resolution:

1. `train4.csv` (working directory)
2. `data/train4.csv` (data folder)

If neither file exists, NB01 raises `FileNotFoundError` and halts.

**Synthetic-data fallback rule.** A synthetic-data fallback is permitted **only if** all
three conditions hold: (i) the fallback is loud — printed and audit-logged as a WARNING at
the moment it fires; (ii) the run is marked **non-authoritative** in the audit log and in
the clean-frame filename (e.g. `*_synthetic.csv`); and (iii) the output artifacts record the
data source as synthetic so no downstream artifact can cite a synthetic run as real. A
silent fallback is a specification violation. This rule replaces the earlier
"no-synthetic-fallback" rule, which was stricter than the demonstration requires; see
`FM-REC-001` (A09) row R-06.

**Status: Decided.**

---

## 3. What is the lineage?

### 3.1 Pipeline lineage

```mermaid
flowchart TD
    A["Fannie Mae.zip (public tape)"] --> B["train4.csv (Kaggle derivative, 1,672,822 × 133)"]
    B --> C["NB01 Phase 2: load + file-hash audit"]
    C --> D["NB01 Phase 3: schema + type reconciliation"]
    D --> E["NB01 Phase 4: missingness profile + handling"]
    E --> F["NB01 Phase 5: pre-registered leakage scan"]
    F --> G["NB01 Phase 6: data-quality score"]
    G --> H["fannie_mae_final_clean.csv (clean frame)"]
    H --> I["NB02–NB06: downstream contract asserts + run-ID reconciliation"]
    I --> J["A11 / DCR §4 (measured values)"]
```

Replace node labels with the exact stages shown in the source lineage diagram if it
depicts more (e.g., separate raw-vs-clean hashes). The diagram is text so a reviewer can
read and diff it.

### 3.2 Source-system lineage

The lineage *inside* Fannie Mae's publication process, and the Kaggle derivative's
construction of rolling windows, `DPD_INT`, and `TARGET` from raw Fannie Mae loan-
performance tapes, is **not recorded in the pipeline**. This is **D1** and **L12**.

### 3.3 Lineage verification

| Check | How it is verified |
| :--- | :--- |
| Clean-frame shape | Header and row count of `fannie_mae_final_clean.csv`, reconciled against NB01 schema declaration |
| Clean-frame content hash | Recorded in the audit log *(populated at execution)* |
| Sample drawn from source | NB01 audit log records the source file hash |
| Downstream contract integrity | NB02–NB06 assert upstream contract presence and reconcile run IDs |

Because source-system lineage is external, it is recorded as **D1**, **L11**, **L12**
(§9). Every measured value in this document's execution counterpart will carry a
pointer to the run whose hash it was recorded under.

---

## 4. What is missing, and how is it handled?

### 4.1 Handling rules (specification)

| Field | Rule |
| :--- | :--- |
| **Investigation threshold** | `20%` — a column above 20% missing is flagged and recorded (WARNING); it is not dropped |
| **Drop threshold** | `50%` — a column above 50% missing is dropped; imputation above this level is not reliable |
| **Numeric imputation** | Median |
| **Categorical imputation** | Mode |
| **Missing indicators** | Created **before** imputation; preserved as `*_missing` columns |
| **Post-imputation state** | Zero missing values in the clean frame *(expected; confirmed at execution)* |
| **Sentinel handling** | Sentinel values (e.g. `999` in `MTH_SINCE_LST_DPD`, `MTH_SINCE_LAST_UPB_INC`) are checked **alongside** `NaN`; a sentinel is treated as missing for the relevant rule and flagged |

**Two-tier threshold (resolves the prior conflict).** The 20% and 50% values are different
controls, not competing values: 20% is an *investigation* threshold (flag and record; the
column stays), 50% is a *drop* threshold (imputation is not credible above this level). The
earlier draft stated a single 20% threshold, which conflicted with NB01's 50% drop rule; the
two-tier rule makes both numbers correct at their respective levels. See `FM-REC-001` (A09)
row R-01.

The pipeline will compute, at NB01 Phase 4 and record in the DCR: total missing values;
count of columns with any missing values; count above 20% (investigation); count above 50%
(drop); and the per-column table of high-missingness columns with counts, percentages, and
structural reasons. These are outputs of the rules above, not inputs to the specification.

**Status: Decided.**

### 4.2 Why indicators are created before imputation

A `*_missing` flag is created for every column with missing values **before** imputation.
This preserves the signal that a value was absent; imputing first and flagging afterward
would destroy it. Together with column-level missingness counts and the documented
median/mode rules, this implements the OSFI E-23 §4.2 data-quality traceability control.

### 4.3 What this means for a reader

Zero missing values in the clean frame means missingness was **handled**, not that it was
harmless. A reader should inspect `*_missing` flags to see where imputation occurred.
Independent median/mode imputation does not preserve cross-column relationships (e.g.
primary vs. co-borrower fields), recorded as **D3** (§9.2).

---

## 5. How is the sample drawn?

- **Method:** simple random sample, without replacement
- **Sample size:** `100,000` rows
- **Random seed:** `42`
- **Sampling fraction:** `5.98%` (`100,000 / 1,672,822`)

The unit question (row vs. distinct loan) is governed by §1.2 and L11. Portfolio-level
figures are reported only after that check is recorded.

---

## 6. How are features screened and split?

### 6.1 Feature decisions (`data/feature_inventory.csv`)

The inventory records, for every clean-frame column: data type, missing percentage,
simplified IV approximation (`|corr| × 0.3`, capped at `0.5` — a univariate linear
screening heuristic, **not** textbook WOE-based IV), inclusion decision
(`INCLUDE` / `EXCLUDE`), and exclusion reason. It is the schema contract between NB01 and
NB02. Because the IV column is univariate linear correlation only, it **must not** be
cited as evidence of multivariate feature strength.

**What the inventory does not record:** feature interactions (D2); categorical encoding
choices (documented in NB02 / `FM-FDL-001`); full narrative rationale (in `FM-FDL-001`).

### 6.2 Development / validation structure

**Deterministic full-sample: no train/validation split.** The ECL demonstration runs
across the full 100,000-row sample using deterministic parameter formulas (analyst-
specified, not fitted; see `FM-AS-001`). There is therefore no split seed, no fold, and
no held-out set; the reproducibility guarantee is the parameter formulas plus the fixed
source seed, not a split. This choice is itself recorded: it is the reason the demonstration
cannot report out-of-sample performance, and it is why §9.4 lists out-of-time /
walk-forward cohorts as a production requirement.

---

## 7. Leakage prevention and diagnostics

### 7.1 Pre-registered leakage list (`KNOWN_LEAKAGE`)

Before data inspection, the pipeline freezes a leakage list (governed in `FM-FDL-001` /
A04) naming post-origination, servicing-outcome, and target-derived columns in
`train4.csv` that must not enter point-in-time / origination feature matrices without
governance approval:

- Post-origination servicing fields and their derivatives (e.g. delinquency-status fields,
  UPB history fields, modification / servicing flags, months-since-* fields)
- Target and target-derived fields: `TARGET`, `DPD_INT`, `delinquency_state`,
  `delinquency_label`, `ifrs9_stage`, `default_flag`
- *(exact column list maintained in `FM-FDL-001` / NB01 Phase 5; this section states the
  rule and the categories, not the enumerated list, to avoid drift)*

### 7.2 Why pre-registered

A post-hoc correlation scan alone cannot distinguish true causal risk drivers from
post-outcome leakage. Freezing `KNOWN_LEAKAGE` before inspection makes exclusions
rule-driven rather than tuned to observed metrics.

### 7.3 Diagnostic leakage scan (NB01 Phase 5)

Two corroborative checks, both recorded in the DCR:

- **Test A:** univariate correlation with `TARGET` `> 0.5` (HIGH if `> 0.6`, MEDIUM if
  `0.5–0.6`).
- **Test B:** missingness–`TARGET` correlation `> 0.15` (HIGH if `> 0.25`, MEDIUM if
  `0.15–0.25`).

Features flagged by the scan but not already in `KNOWN_LEAKAGE` are routed to
`FM-FDL-001` (A04) for analyst review. The *outcome* of this scan is recorded in the DCR,
not here.

---

## 8. Data quality score

The pipeline computes a score from four penalty components:

| Penalty | Contribution rule | What it measures |
| :--- | :--- | :--- |
| **Missingness** | Average missingness across columns with missing values, halved, capped at 30 | Missingness |
| **Duplicates** | Count of duplicate rows in the clean frame | Duplicates |
| **Leakage** | 3 per leakage feature, capped at 15 | Leakage |
| **Macro gap** | 5 (fixed) | Absence of macro time-series |

Bands: `GOOD ≥ 80`, `MODERATE ≥ 60`, `POOR ≥ 40`, `CRITICAL < 40` — **descriptive
conventions, not DCR pass/fail thresholds.** The score is *diagnostic, not a decision*.
The measured score and component breakdown are recorded in the DCR *(populated at
execution)* and read alongside §9. A low score signals known structural properties of the
public dataset (structural missingness on optional fields, post-origination columns in the
raw tape, no macro variables) — not a defect in the pipeline.

---

## 9. Limitations and fitness for purpose

### 9.1 Model & data limitations (`L1`–`L12`)

| ID | Limitation | Impact | Source |
| :--- | :--- | :--- | :--- |
| **L1** | PD–LGD correlation is constructed | Convexity illustrative, not empirical | `notebook_03_limitations.csv` |
| **L2** | SICR uses top-decile proxy | Stage 2 illustrative, not observed SICR | `notebook_03_limitations.csv` |
| **L3** | LGD is a function of PD | Average LGD illustrative *(value in DCR)* | `notebook_03_limitations.csv` |
| **L4** | Prepayment/curtailment are assumptions | EAD approximate | `notebook_03_limitations.csv` |
| **L5** | EIR is industry average | Discounting approximate | `notebook_03_limitations.csv` |
| **L6** | PD cap masks tail convexity | Tail ECL understated pre-cap | `notebook_03_limitations.csv` |
| **L7** | Fairness testing incomplete | No direct protected attributes | `notebook_04_limitations.csv` |
| **L8** | U.S. data as Canadian proxy | Results illustrative | `notebook_04_limitations.csv` |
| **L9** | Scenario weights/multipliers assumption-based | Scenario severity directional | `notebook_04_limitations.csv` |
| **L10** | Capital coverage is diagnostic, not adequacy | CET1 is a ratio of RWA, not assets | `notebook_04_limitations.csv` |
| **L11** | Unit of analysis unverified (loan-month vs. distinct loan) | Portfolio counts and dollar totals conditional on row-level assumption | A01 §4; CFR |
| **L12** | Target construction (`TARGET` / `DPD_INT`) unverified | Default rate and IFRS 9 stage mapping conditional on undocumented Kaggle derivation | A01 §5; CFR |

### 9.2 Data-specific limitations (`D1`–`D4`)

| ID | Limitation | Why |
| :--- | :--- | :--- |
| **D1** | Source-system lineage not recorded | The pipeline records sample provenance (source hash) but not Fannie Mae / Kaggle upstream transformation logic |
| **D2** | IV column is a simplified approximation | Univariate correlation heuristic (`|corr| × 0.3`) does not capture nonlinearity or interactions |
| **D3** | Joint/co-borrower imputation is independent | Median/mode imputation does not preserve conditional relationships across related columns |
| **D4** | Panel deduplication not independently audited | Row-level duplicate check exists; deduplication by `ID` × `YEARMONTH` is not separately audited *(count in DCR)* |

### 9.3 Fitness-for-purpose determination

**Fit for IFRS 9 ECL methodology demonstration with documented caveats (L1–L12, D1–D4);
not fit for production allowance recognition, regulatory capital calculation, or
borrower-level decisions.** The dataset supports a reproducible end-to-end demonstration
(PD, LGD, EAD, staging proxies, four-scenario probability weighting, register guards) with
audit trails. It lacks observed post-origination credit bureau updates, empirical recovery
cash flows, macro indicators, Canadian mortgages, direct protected attributes, and verified
`TARGET`/`ID` panel lineage — so it does not support production provisioning or
compliance claims.

### 9.4 What the data would need to support a production implementation

- **Verified loan-level and loan-month lineage** — resolving L11 and L12.
- **Current credit characteristics** — replacing the SICR top-decile proxy (L2).
- **Empirical workout / recovery data** — calibrating LGD from realized post-default cash
  flows (L3).
- **Macroeconomic indicators** — linking scenario ECL to validated macro drivers (L9).
- **Canadian portfolio data** — validating on target-jurisdiction mortgages (L8).
- **Protected attributes** — direct fair-lending / disparate-impact testing (L7).
- **Out-of-time / walk-forward cohorts** — replacing the unstratified row sample and the
  deterministic full-sample design (§6.2).

---

## 10. Data governance and access

### 10.1 Classification

| Field | Value |
| :--- | :--- |
| **Classification** | Public — Fannie Mae Single-Family Loan Performance |
| **Sensitive attributes** | None; no direct protected-class attributes, no borrower names/SSNs |
| **Geographic granularity** | State, MSA, 3-digit ZIP — used solely as geographic fairness proxies (L7), not as borrower identifiers |
| **Re-identification risk** | Low: loan `ID` is Fannie-internal (not a borrower identifier) and geography is coarse (3-digit ZIP) |

### 10.2 Access controls

Not applicable — data is public. Execution integrity is governed by the notebook
environment, file-hash verification, and run-ID logging *(populated at execution)*.

### 10.3 Retention and deletion

Not applicable — data is public. The clean frame, audit logs, manifests, and content
hashes are retained in the repository for third-party reproducibility.

---

## 11. Document control

| Field | Value |
| :--- | :--- |
| **Document ID** | `MAP-DS-FM-001` |
| **Version** | `1.0.0-pre-execution` |
| **Status** | Pre-execution specification. All measured values are outputs of these rules and appear in NB01 / DCR §4 / A11. |
| **Owner** | *(populated at execution run)* |
| **Supersedes** | `0.1` |
| **Related documents** | `FM-PDR-001` (A01), `FM-AS-001` (A02), `FM-FDL-001` (A04), `FM-DCR-001` (A07), `FM-CFR-001` |
| **Next review** | At the next DCR MAJOR bump, or when §1.2 / §6.2 checks are recorded |
