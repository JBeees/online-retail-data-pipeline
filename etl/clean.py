"""
etl/clean.py
------------
Step 2: Clean - Handle cancellations, nulls, negatives, and duplicates.
"""

import pandas as pd


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply all cleaning steps to the raw retail DataFrame.

    Cleaning steps:
        1. Remove cancelled transactions (InvoiceNo starts with 'C')
        2. Remove rows with non-positive Quantity
        3. Remove rows with non-positive UnitPrice
        4. Drop rows missing Description or CustomerID
        5. Strip whitespace from string columns
        6. Drop duplicate rows

    Args:
        df: Raw DataFrame from extract step.

    Returns:
        Cleaned DataFrame.
    """
    print(f"\n[CLEAN] Starting with {len(df):,} rows")
    original_count = len(df)

    # --- 1. Remove cancelled transactions ---
    cancelled_mask = df["InvoiceNo"].str.startswith("C", na=False)
    df = df[~cancelled_mask]
    print(f"[CLEAN] Removed {cancelled_mask.sum():,} cancelled transactions → {len(df):,} rows remaining")

    # --- 2. Remove non-positive quantities ---
    before = len(df)
    df = df[df["Quantity"] > 0]
    print(f"[CLEAN] Removed {before - len(df):,} non-positive Quantity rows → {len(df):,} rows remaining")

    # --- 3. Remove non-positive unit prices ---
    before = len(df)
    df = df[df["UnitPrice"].round(2) > 0.0] 
    print(f"[CLEAN] Removed {before - len(df):,} non-positive UnitPrice rows → {len(df):,} rows remaining")

    # --- 4. Drop rows missing critical fields ---
    before = len(df)
    df = df.dropna(subset=["Description", "CustomerID"])
    print(f"[CLEAN] Removed {before - len(df):,} rows with missing Description/CustomerID → {len(df):,} rows remaining")

    # --- 5. Strip whitespace from strings ---
    str_cols = df.select_dtypes(include="object").columns
    df[str_cols] = df[str_cols].apply(lambda col: col.str.strip())

    # --- 6. Drop duplicate rows ---
    before = len(df)
    df = df.drop_duplicates()
    print(f"[CLEAN] Removed {before - len(df):,} duplicate rows → {len(df):,} rows remaining")

    print(f"\n[CLEAN] ✅ Cleaning complete. Retained {len(df):,} / {original_count:,} rows "
          f"({len(df)/original_count:.1%})")
    return df.reset_index(drop=True)
