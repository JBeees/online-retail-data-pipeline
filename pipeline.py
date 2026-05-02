"""
pipeline.py
-----------
Main entry point — runs the full ETL pipeline end-to-end.

Usage:
    python pipeline.py
    python pipeline.py --csv data/online_retail.csv
"""

import argparse
import time

from etl.extract   import load_raw_data
from etl.clean     import clean_data
from etl.transform import transform_data
from db.load       import load_all, get_engine


def run(csv_path: str = "data/online_retail.csv") -> None:
    start = time.time()
    print("=" * 60)
    print("  🛒  Retail Data Engineering Pipeline")
    print("=" * 60)

    # 1. Extract
    raw_df = load_raw_data(csv_path)

    # 2. Clean
    clean_df = clean_data(raw_df)

    # 3. Transform
    tables = transform_data(clean_df)

    # 4. Load
    engine = get_engine()
    load_all(tables, engine)

    elapsed = time.time() - start
    print(f"\n{'='*60}")
    print(f"  ✅  Pipeline finished in {elapsed:.1f}s")
    print(f"  👉  Open pgAdmin at http://localhost:5050 to explore data")
    print(f"  👉  Run analytics: psql -f analytics/queries.sql")
    print(f"  👉  Generate charts: python dashboard/dashboard.py")
    print("=" * 60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the Retail ETL pipeline")
    parser.add_argument("--csv", default="data/online_retail.csv",
                        help="Path to the raw CSV dataset")
    args = parser.parse_args()
    run(args.csv)
