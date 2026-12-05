# Notebooks

Two notebooks, run in order. NB02 raises `FileNotFoundError` if NB01's clean frame is absent; it does not fall back to another data source.

## Run order

1. `notebook_01_data_preparation.ipynb`
2. `notebook_02_ecl_computation.ipynb`

## Notebook 01 — Data Preparation

**Consumes:** the Fannie Mae tape (`Fannie Mae.zip` → `train4.csv`), placed per `../data/README.md`.

**Produces:**
- `data/fannie_mae_final_clean.csv` — the clean frame (100,000 × 179)
- `data/assumptions_register.csv`
- `outputs/data_quality_report_enhanced.txt`
- `outputs/data_cleaning_documentation.txt`
- `logs/ecl_audit_trail_<run_id>.log`

**What it does:** loads the tape, draws the 100,000-row random sample (seed 42), runs the L11 unit-of-analysis check and the L12 target-construction check, constructs the fixed-domain PD and the constructed LGD, imputes missingness (median/mode), creates `*_missing` indicators before imputation, and winsorizes the five primary risk drivers at the 1st/99th percentiles.

**Failure modes:**
- Missing ZIP → synthetic fallback, loud and recorded, output named `*_synthetic.csv`, `NON_AUTHORITATIVE = True`. The fallback does not fire on an authoritative run.
- Missing `TARGET` → the loader creates a default from `CUR_UBP / ORG_UPB` or from the risk score; both paths are logged.

**What it does not do:** it does not compute EAD, ECL, or staging. Those are NB02's.

## Notebook 02 — ECL Computation

**Consumes:** `data/fannie_mae_final_clean.csv`.

**Produces:**
- `outputs/reports/ecl_results.json` — the NB02 → NB03 contract
- `logs/ecl_compute_audit_<run_id>.log`

**What it does:** computes EAD (A05 §4.2), unconditional ECL (A05 §2, §5.3), staging (A05 §3.3, with the L12 condition disclosed), stage PD multipliers (A05 §5.1), four scenarios weighted and summed (A05 §5.2), portfolio aggregation, and the A07 guards AP-02 through AP-05.

**Failure modes:**
- Missing required columns in the clean frame → `ValueError` before any computation.
- Guards fire → AP-02 and AP-03 report FAILED on the current run; AP-05 reports NOT_ASSESSED. These are recorded, not suppressed.

**What it does not do:** it does not author a verdict. `ecl_results.json` names `risk_score`, `risk_rating`, `recommendation`, `validation_verdict`, and `fairness_status` as fields it does not contain. NB03 owns those.

## Where the specs are

Every number in either notebook is traceable to one of the governance artifacts (`../governance/`): A03 for data handling, A05 for the mechanism, A07 for the guard thresholds, A08 for the technique rationale, A09 for what was fixed and what remains open. Read A09 first if you want to understand what the current run does versus what it was specified to do.
