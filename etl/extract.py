"""
etl/extract.py
--------------
Step 1: Extract - Load raw CSV data from disk.
"""

import pandas as pd
import os


def load_raw_data(filepath: str = "data/online_retail.csv") -> pd.DataFrame:
    """
    Load the raw Online Retail CSV dataset.

    Args:
        filepath: Path to the CSV file.

    Returns:
        Raw DataFrame.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(
            f"Dataset not found at '{filepath}'.\n"
            "Please download it from:\n"
            "https://www.kaggle.com/datasets/thedevastator/online-retail-transaction-data\n"
            "and place the CSV as 'data/online_retail.csv'."
        )

    print(f"[EXTRACT] Loading data from: {filepath}")

    df = pd.read_csv(
        filepath,
        encoding="ISO-8859-1",   # handles special characters in Description
        dtype={"InvoiceNo": str, "StockCode": str, "CustomerID": str},
    )

    print(f"[EXTRACT] Loaded {len(df):,} rows × {len(df.columns)} columns")
    print(f"[EXTRACT] Columns: {list(df.columns)}")
    return df
