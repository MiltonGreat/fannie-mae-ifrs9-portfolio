# Run manifest

Every committed artifact, the notebook that produced it, the run ID, and the SHA-256-16 hash. `run/verify.py` checks this table against the committed files.

The clean frame is not committed (see `data/README.md`); its hash is recorded here so a regenerated frame can be compared against the run that produced the committed outputs.

| Artifact | Produced by | Run ID | SHA-256-16 |
|---|---|---|---|
| `data/assumptions_register.csv` | NB01 | 20261202_153118 | `fdfc792f14b5eeac` |
| `data/fannie_mae_final_clean.csv` | NB01 | 20261202_153118 | `c0b5546e5bbd8a73` |
| `outputs/data_quality_report_enhanced.txt` | NB01 | 20261202_153118 | `c2b5b1a1bf29fa45` |
| `outputs/data_cleaning_documentation.txt` | NB01 | 20261202_153118 | `81a4b17334e1bcc8` |
| `outputs/reports/ecl_results.json` | NB02 | 20261203_125831 | `724fed060ac95948` |
