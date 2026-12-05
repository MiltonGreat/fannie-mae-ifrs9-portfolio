================================================================================
POWER BI EXPORTS — DATA DICTIONARY
Run ID: 20261110_174401
Notebook Version: 1.2
NB03 contract run_id: 20261022_133307
NB04 contract run_id: 20261110_165802
================================================================================

## fact_loan_portfolio.csv
One row per loan. Origination and derived risk characteristics.

| Column | Type | Description |
|--------|------|-------------|
| default | int | 1 = default, 0 = performing |
| ORG_UPB | float | Original unpaid principal balance |
| ORG_LTV | float | Original loan-to-value ratio (%) |
| DTI | float | Debt-to-income ratio (%) |
| FICO_BOR | int | Borrower FICO at origination |
| AGE | float | Loan age (months) |
| PROP_TYPE | str | Property type (SF, PU, CO, MH, CP) |
| OCCU_STAT | str | Occupancy status (P, S, I) |
| default_flag | str | 'Performing' or 'Default' |
| fico_band | str | FICO band (Low, Medium, High, Very High) |
| ltv_band | str | LTV band (Low, Medium, High) |
| age_band | str | Age band (0-12m, 12-24m, etc.) |
| pd_estimate | float | Estimated probability of default |
| lgd_final | float | Estimated loss given default |
| ead_final | float | Estimated exposure at default |
| run_id | str | Reproducibility identifier |
| notebook_version | str | Version of the pipeline |

## fact_segment_analysis.csv
One row per (Segment_Type, Category). Default rates by segment.

| Column | Type | Description |
|--------|------|-------------|
| Segment_Type | str | FICO / LTV / Property Type |
| Category | str | Segment value |
| Default_Rate | float | Default rate within segment |
| Count | int | Loans in segment |

## fact_scenario_analysis.csv
One row per scenario (baseline, adverse, severely_adverse, tail_risk).
Values read from NB04 contract — NOT recomputed here.

| Column | Type | Description |
|--------|------|-------------|
| Scenario | str | Scenario name |
| PD | float | Scenario PD (capped at 0.20) |
| LGD | float | Scenario LGD (capped at 0.90) |
| ECL | float | Scenario ECL per loan |
| Weight | float | Probability weight |
| Weighted_ECL | float | ECL × weight |

## fact_capital_coverage.csv
Coverage diagnostic — NOT capital adequacy. Shows portfolio ECL as % of total assets.

| Column | Type | Description |
|--------|------|-------------|
| Scenario | str | Scenario name |
| Portfolio_ECL | float | Scenario ECL × portfolio size |
| Total_Assets | float | Assumed total assets (from NB04 contract) |
| ECL_Pct_of_Assets | float | ECL as % of total assets |

## fact_ifrs9_stages.csv
One row per IFRS 9 stage. Values from NB03 contract.

| Column | Type | Description |
|--------|------|-------------|
| Stage | str | Stage 1 / Stage 2 / Stage 3 |
| Percentage | float | Proportion of portfolio |
| Count | int | Loan count |

## fact_fairness_testing.csv
Fairness testing results. Values from NB04 contract.

| Column | Type | Description |
|--------|------|-------------|
| Attribute | str | Protected attribute or geographic proxy |
| Cardinality | int | Number of groups |
| DI_Ratio | float | Disparate impact ratio |
| Pass_4_5ths | bool | DI ≥ 0.80 |
| Interpretation | str | 'UNRELIABLE — high cardinality (>50)' if cardinality > 50; otherwise 'DI≥0.80' or 'DI<0.80' |

## summary_metrics.csv
Key metrics for dashboard display. Fairness Testing Status is a neutral label:
  * 'TESTED — see data dictionary'
  * 'NOT ASSESSED — no protected attributes'

## dim_segment.csv
Segment dimension table.

| Column | Type | Description |
|--------|------|-------------|
| Segment_Type | str | FICO / LTV / Property Type / Loan Age / DTI |
| Segment_Description | str | Human-readable band description |

## manifest.csv
Reproducibility manifest — hash + size for every file in this directory.

## LIMITATIONS
- All metrics are derived from a 100,000-row random sample of Fannie Mae data.
- US data is used as a proxy for a Canadian bank portfolio.
- LGD is constructed as a function of PD (not empirically calibrated).
- SICR uses a proxy rule (not true SICR).
- Fairness testing on geographic proxies is unreliable at high cardinality.

## NOTE — Fairness testing
The 4/5ths rule is designed for low-cardinality attributes. High cardinality
(>50 groups) produces degenerate results. The Interpretation column indicates
whether a result is UNRELIABLE.

## NOTE — Capital coverage
This is a coverage diagnostic (ECL as % of total assets). It is NOT a capital
adequacy measure. Capital adequacy requires risk-weighted assets.