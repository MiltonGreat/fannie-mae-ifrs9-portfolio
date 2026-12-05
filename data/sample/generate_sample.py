"""
Generate data/sample/fannie_mae_final_clean_sample.csv from the clean frame.

The sample is the first 100 rows plus the header. It is committed so a reader
can inspect the schema without running the pipeline. It is not the data.

Usage:
    python data/sample/generate_sample.py
    python data/sample/generate_sample.py --rows 200   # override row count
"""
import argparse
import sys
from pathlib import Path

import pandas as pd


REPO = Path(__file__).resolve().parent.parent.parent
CLEAN_FRAME = REPO / "data" / "fannie_mae_final_clean.csv"
SAMPLE_OUT = REPO / "data" / "sample" / "fannie_mae_final_clean_sample.csv"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rows", type=int, default=100, help="number of rows to include (default: 100)")
    args = ap.parse_args()

    if not CLEAN_FRAME.exists():
        print(f"missing clean frame: {CLEAN_FRAME}")
        print("Run NB01 first to produce data/fannie_mae_final_clean.csv.")
        return 1

    df = pd.read_csv(CLEAN_FRAME, nrows=args.rows)
    SAMPLE_OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(SAMPLE_OUT, index=False)

    print(f"wrote {len(df)} rows × {len(df.columns)} columns to {SAMPLE_OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
