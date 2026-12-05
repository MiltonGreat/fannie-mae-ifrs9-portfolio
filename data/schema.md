# Clean Frame Schema

`data/fannie_mae_final_clean.csv` has 179 columns on the committed run (`100,000 × 179`, NB01 run `20260921_130428`). The columns fall into five categories. The exact 179-column list is the header of the committed file; this document names each category and the columns in it.

> **Leakage note.** Many of the inherited columns are **post-origination performance fields** (delinquency history, UPB change history, servicing/modification flags). They are in the frame because the tape contains them; they are not originations-time features. A04 §1.3's `KNOWN_LEAKAGE` list is the control for excluding them from a predictor matrix. That list is currently partial (A09 D-08 records the gap). If you build a model on this frame, do not treat the presence of a column as permission to use it.

## Categories

| Category | Count | Examples | Constructed by |
|---|---|---|---|
| Origination and static fields | ~60 | `ORG_UPB`, `ORG_LTV`, `ORG_CLTV`, `ORG_TERM`, `DTI`, `FICO_BOR`, `FICO_CO_BOR`, `PROP_TYPE`, `OCCU_STAT`, `PROP_STATE`, `MSA`, `ZIP`, `NUM_BOR`, `FIRST_HOME_FLAG`, `HIGH_BAL_FLAG`, `INSUR_TYPE`, `SPECIAL_PROG` | Inherited from the tape |
| Post-origination performance fields | ~55 | `CUR_UBP`, `DPD_INT`, `DPD_DIFF`, `UBP_DELTA_RAT`, `MATURITY_DIFF`, `UBP_CHANGE_STATUS_*`, `CUR_IR_SP_*`, all `*_3M` / `*_6M` / `*_12M` rolling-window columns, `*_TIMES_*` counts, `*_RANGE_*` columns, `MOD_FLAG`, `SER_FLAG`, `MTH_SINCE_LST_DPD`, `MTH_SINCE_LAST_UPB_INC` | Inherited from the tape; **`KNOWN_LEAKAGE` candidates** |
| Target and target-derived | 3 | `TARGET`, `default`, `delinquency_state`, `delinquency_label` | `default` and the delinquency fields constructed by NB01; `TARGET` inherited |
| Constructed per-loan | 9 | `pd_estimate`, `lgd_correlated`, `lgd_final`, `risk_fico`, `risk_ltv`, `upb_ratio` | Constructed by NB01 |
| Missing indicators | 37 | `FICO_CO_BOR_missing`, `pd_estimate_missing`, `lgd_correlated_missing`, `DTI_missing`, … | Constructed by NB01, before imputation |

*(The counts above sum to more than 179 because some columns are in more than one thematic category — e.g. `default` is both target and constructed. The per-category listing below is the exhaustive one.)*

## Column-by-category listing

### Identifiers and time

`ID`, `YEARMONTH`

- `ID` is the Fannie-internal loan identifier. **It repeats across loan-month rows** (L11 confirmed open on the reconciled NB01: 100,000 rows, 65,057 unique IDs). It is not a borrower identifier.
- `YEARMONTH` is the reporting month, not the origination month. A "vintage" grouped by it is a calendar-month pattern, not an origination cohort.

### Origination and static fields (inherited)

`CHANNEL`, `SEL_NAME`, `SER_NAME`, `ORG_IR`, `ORG_UPB`, `ORG_TERM`, `LEGAL_MATURITY`, `MTH_MATURITY`, `ORG_LTV`, `ORG_CLTV`, `NUM_BOR`, `DTI`, `FICO_BOR`, `FICO_CO_BOR`, `FIRST_HOME_FLAG`, `PROP_TYPE`, `NUM_UNIT`, `OCCU_STAT`, `PROP_STATE`, `MSA`, `ZIP`, `INSUR_PCT`, `INSUR_TYPE`, `SPECIAL_PROG`, `RELOCATION_FLAG`, `VALUATION`, `HIGH_BAL_FLAG`, `ORG_VALUE`

`ORG_VALUE` is a derived value (typically `ORG_UPB / (ORG_LTV/100)`); it is inherited, not constructed by NB01. `LEGAL_MATURITY` and `MTH_MATURITY` are loan-maturity fields present in the tape.

### Post-origination performance fields (inherited — `KNOWN_LEAKAGE` candidates)

`CUR_IR_RAW`, `CUR_UBP`, `AGE`, `DPD_INT`, `BAL_RAT`, `CUR_IR_SP`, `LOAN_AGE_PCT`, `CLTV_DIFF`, `FICO_MIN`, `FICO_ABS_DIFF`, `UBP_DIFF_RAW`, `MATURITY_DIFF`, `DPD_DIFF`, `UBP_DELTA_RAT`

Rolling-window families (3M / 6M / 12M):
`CUR_IR_SP_MIN_*`, `CUR_IR_SP_MAX_*`, `CUR_IR_SP_MEAN_*`, `CUR_IR_SP_STD_*`, `CUR_IR_SP_RANGE_*`
`DPD_INT_MAX_*`
`UBP_DELTA_RAT_MIN_*`, `UBP_DELTA_RAT_MAX_*`, `UBP_DELTA_RAT_MEAN_*`, `UBP_DELTA_RAT_STD_*`, `UBP_DELTA_RAT_RANGE_*`
`MATURITY_DIFF_MIN_*`, `MATURITY_DIFF_MAX_*`, `MATURITY_DIFF_STD_*`, `MATURITY_DIFF_RANGE_*`
`UBP_CHANGE_STATUS_MIN_*`, `UBP_CHANGE_STATUS_MAX_*`, `UBP_CHANGE_STATUS_STD_*`, `UBP_CHANGE_STATUS_RANGE_*`
`DPD_DIFF_MAX_*`, `DPD_DIFF_STD_*`

Event-count families (3M / 6M / 12M):
`DPD_30_TIMES_*`, `DPD_60_TIMES_*`, `DPD_90_TIMES_*`
`UBP_UP_TIMES_*`, `UBP_FLAT_TIMES_*`
`DPD_UP_TIMES_*`, `DPD_FLAT_TIMES_*`

Servicing and modification flags:
`MOD_FLAG`, `SER_FLAG`, `MTH_SINCE_LST_DPD`, `MTH_SINCE_LAST_UPB_INC`

**Why these are `KNOWN_LEAKAGE` candidates.** Every field in this section is observed *after* origination — a delinquency history, a UPB trajectory, a rate-spread history, a servicing event. A model that uses them to predict `default` is learning from post-outcome data. A04 §1.3 names the categories; the full per-column exclusion is A09 D-08 (partially implemented).

`AGE` is the exception: it is a current-state field (months since origination at the reporting date) and is a legitimate origination-time-adjacent feature. It is used by NB03 as a risk driver and by the reconciled NB02 for EAD.

### Target and target-derived

`TARGET`, `default`, `delinquency_state`, `delinquency_label`

- `default` is `TARGET` renamed by NB01.
- **L12 status (six-notebook pipeline): unresolved in this pipeline; closed as loan-month delinquency in the reconciled pair.** NB01 in the six-notebook pipeline does not run the L12 check. The reconciled NB01 (in `governance/` and the case study) recorded that `TARGET` groups perfectly with `DPD_INT` (100% at `DPD_INT=1`, 0.80% at `DPD_INT=0`), consistent with a loan-month delinquency flag. **The six-notebook clean frame's `default` carries the same construction**; a reader using this frame should treat `default` as a loan-month delinquency indicator, not a lifetime default flag.
- `delinquency_state = default × 5`; `delinquency_label` maps `0 → "Current"`, `5 → "180+ DPD"`. These are derived from `default` and are target-derived.

### Constructed per-loan (NB01)

`pd_estimate`, `lgd_correlated`, `lgd_final`, `risk_fico`, `risk_ltv`, `upb_ratio`

- `pd_estimate`: `0.01 + 0.09 × (risk_score / max(risk_score))`, clipped `[0.01, 0.20]`. **The `max()` normalizer makes PD a function of the sample**, not of the loan's own features; the reconciled NB01 replaces this with a fixed-domain construction. See A09 D-01/D-02.
- `lgd_correlated`: `0.10 + 0.80 × clip(pd_estimate, 0, 1)`. This is the mechanism that makes LGD a function of PD (L1/L3).
- `lgd_final`: `lgd_correlated` plus the `PROP_TYPE` adjustment, clipped `[0.10, 0.90]`.
- `risk_fico`, `risk_ltv`: S-curve transforms of `FICO_BOR` and `ORG_LTV`.
- `upb_ratio`: `CUR_UBP / ORG_UPB`. Note that `CUR_UBP` is a post-origination field, so `upb_ratio` is post-origination-derived and is a `KNOWN_LEAKAGE` candidate.

### Missing indicators (NB01, 37)

`FICO_CO_BOR_missing`, `FICO_BOR_missing`, `FICO_ABS_DIFF_missing`, `FICO_MIN_missing`, `MATURITY_DIFF_STD_3M_missing`, `MATURITY_DIFF_STD_6M_missing`, `MATURITY_DIFF_STD_12M_missing`, `UBP_DELTA_RAT_STD_3M_missing`, `UBP_DELTA_RAT_STD_6M_missing`, `UBP_DELTA_RAT_STD_12M_missing`, `UBP_CHANGE_STATUS_STD_3M_missing`, `UBP_CHANGE_STATUS_STD_6M_missing`, `UBP_CHANGE_STATUS_STD_12M_missing`, `DPD_DIFF_STD_3M_missing`, `DPD_DIFF_STD_6M_missing`, `DPD_DIFF_STD_12M_missing`, `CUR_IR_SP_STD_3M_missing`, `CUR_IR_SP_STD_6M_missing`, `CUR_IR_SP_STD_12M_missing`, `UBP_DIFF_RAW_missing`, `MTH_MATURITY_missing`, `MATURITY_DIFF_missing`, `DTI_missing`, `MATURITY_DIFF_MIN_3M_missing`, `MATURITY_DIFF_MAX_3M_missing`, `MATURITY_DIFF_RANGE_3M_missing`, `MATURITY_DIFF_RANGE_6M_missing`, `MATURITY_DIFF_RANGE_12M_missing`, `MATURITY_DIFF_MIN_6M_missing`, `MATURITY_DIFF_MAX_6M_missing`, `MATURITY_DIFF_MIN_12M_missing`, `MATURITY_DIFF_MAX_12M_missing`, `SEL_NAME_missing`, `pd_estimate_missing`, `lgd_correlated_missing`, `lgd_final_missing`, `risk_fico_missing`

Each is `1` where the source column was `NaN` before imputation, `0` otherwise. They are created **before** imputation so the information that a value was absent is preserved.

## What is NOT in the frame

- **No `ead_final`, `stage`, `stage_pd`, `ecl_*`.** Those are NB03/NB02-of-the-reconciled-pair computations, not NB01's.
- **No `*_band` columns.** `fico_band`, `ltv_band`, `age_band`, and `pd_quintile` are created by NB02 (EDA) at analysis time, not saved to the frame.
- **No `NON_AUTHORITATIVE` flag column.** The six-notebook NB01 does not add one; the reconciled NB01 does (as a suffix on the filename and a field in `ecl_results.json`, not as a column).

## The hashes

The committed clean frame's SHA-256-16 is in `run_manifest.md`. If your run's hash differs, your frame is not the one the committed outputs were produced from.
