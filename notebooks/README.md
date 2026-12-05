# Notebooks

Six notebooks, run in order. Each consumes the preceding one's outputs and asserts the presence of upstream contracts at start; a missing upstream file halts the notebook with a `FileNotFoundError` rather than silently falling back to defaults (with one exception, NB02, noted below).

## Run order

1. `01_Data_Loading_&_Cleaning__Fannie_Mae.ipynb`
2. `02_eda_and_risk_factor_analysis__Fannie_Mae.ipynb`
3. `03_ifrs9_pd_lgd_ead_calibration__Fannie_Mae.ipynb`
4. `04_stress_testing_and_scenario_analysis__Fannie_Mae.ipynb`
5. `05_compliance_reporting_and_dashboard__Fannie_Mae.ipynb`
6. `06_Export_Your_Data_for_Power_BI__Fannie_Mae.ipynb`

## Notebook 01 — Data Loading & Cleaning

**Consumes:** `Fannie Mae.zip` → `train4.csv`, placed per `../data/README.md`.

**Produces:**
- `data/fannie_mae_raw_sample.csv`
- `data/fannie_mae_final_clean.csv` — the clean frame (100,000 × 179 on the committed run)
- `data/assumptions_register.csv`
- `outputs/data_quality_report_enhanced.txt`
- `outputs/data_cleaning_documentation.txt`
- `logs/ecl_audit_trail_<run_id>.log`

**What it does:** loads the tape, draws the 100,000-row random sample (seed 42), constructs PD and LGD from the four primary risk factors, creates 37 missing indicators before imputation, imputes (median/mode), and winsorizes the five primary risk drivers at the 1st/99th percentiles.

**Failure modes:**
- Missing ZIP → synthetic fallback (`create_synthetic_fannie_mae_data`); the fallback is **not** marked non-authoritative in this version, and the output is saved under the same `data/fannie_mae_final_clean.csv` name. This is a known limitation of the six-notebook pipeline; the reconciled NB01 adds a `NON_AUTHORITATIVE` flag and a `*_synthetic.csv` suffix, which the six-notebook version does not.
- Missing `TARGET` → the loader creates a default from `CUR_UBP / ORG_UPB`, or from the risk score if that column is absent. Both paths are logged but not flagged as findings.
- **`winsorize_column` returns `(data, None)` for non-numeric columns, and the caller appends `outlier_info` unconditionally.** On the current run all five key columns are numeric, so this never fires. If a future version adds a non-numeric key column, the append will raise on `None['total_outliers']`; the fix is a one-line `if outlier_info:` guard before the append.

**What it does not do:** it does not compute EAD, ECL, or staging. Those are NB03's.

## Notebook 02 — EDA and Risk Factor Analysis

**Consumes:** `data/fannie_mae_final_clean.csv` (fallback: `data/fannie_mae_cleaned.csv`).

**Produces:** no committed files. This notebook prints univariate statistics, banded segment analyses with chi-square tests, correlation matrices, a vintage analysis, and boxplot comparisons. It is an analysis notebook, not an artifact-producing one.

**What it does:** bands the key risk factors (`fico_band`, `ltv_band`, `age_band`), computes default rates per band, tests for statistical significance, and produces the PD-LGD correlation diagnostic.

**Failure modes:**
- Missing clean frame → `FileNotFoundError` after trying `data/fannie_mae_cleaned.csv`. The error message says "Please run Notebook 01 first."
- **PD/LGD fallback.** If `pd_estimate` or `lgd_final` is absent from the clean frame, NB02 recreates both from the available risk factors using the same `max()` normalizer as NB01. This is **not** the same construction as NB01's (it is a smaller version of it), and it means the six-notebook pipeline has two writers of PD/LGD whose formulas can diverge. On a normal run NB01's columns are present and the fallback is not exercised. Documented as a divergence in A09.

## Notebook 03 — IFRS 9 PD/LGD/EAD Calibration

**Consumes:** `data/fannie_mae_final_clean.csv`.

**Produces:** `outputs/reports/pd_lgd_ead_calibration_summary_v1_2.txt` (and `notebook_03_parameters.json`, the calibration contract).

**What it does:** PD calibration, LGD with collateral segmentation (base 45% + age/LTV/property adjustments), EAD derivation, and per-scenario ECL. This is the notebook whose output the README's headline numbers come from.

**Failure modes:** missing clean frame → `FileNotFoundError`.

## Notebook 04 — Stress Testing and Scenario Analysis

**Consumes:** the NB03 calibration contract (`notebook_03_parameters.json`) and the clean frame.

**Produces:** `outputs/notebook_04_results.json` (the downstream contract).

**What it does:** scenario ECLs, PD-cap sensitivity, the severity calibration check against 2008–2010, the capital-coverage diagnostic, and fairness testing on geographic proxies with the `UNRELIABLE` flag.

**Failure modes:** missing contract → `FileNotFoundError`.

## Notebook 05 — Compliance Reporting and Dashboard

**Consumes:** the artifacts from NB01–NB04, verified to exist before the report is written.

**Produces:**
- `outputs/reports/ifrs9_compliance_report_v1_2.txt`
- `outputs/reports/decision_log_v1_2.txt`
- `outputs/reports/manifest_pipeline_v1_2.csv`
- `outputs/assumptions_register_narrative.md`

**What it does:** writes the compliance report, decision log, and manifest. Every compliance status is an `[ANALYST: insert status]` placeholder; the notebook asserts that the executive summary contains no `Compliant`, `PASS`, `Adequate`, `Validated`, or `Inadequate` tokens.

**Failure modes:** missing upstream artifact → the compliance table's evidence check fails, and the notebook raises.

## Notebook 06 — Power BI Export

**Consumes:** the artifacts from NB01–NB05.

**Produces:** `powerbi_exports/` — fact and dimension tables, data dictionary, manifest.

**What it does:** exports the star-schema tables and the data dictionary. Asserts that no ROC/AUC function is in the namespace (C5 scope guard).

**Failure modes:** missing upstream artifact → the manifest verification raises.

## On the reconciled pair

The repository also contains, in `governance/` and in the case study, the **reconciled successors** to NB01 and NB02 (a fixed-domain PD construction, a loud non-authoritative fallback, the L11/L12 checks, and an `ecl_results.json` contract with a `does_not_contain` field). Those successors are not in `notebooks/`; the six notebooks are the pipeline as it ran. A reader who wants the reconciled state should read `governance/reconciliation-record.md`, which documents what the successors fix and what remains open.
