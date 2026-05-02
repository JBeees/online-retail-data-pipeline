"""
etl/transform.py
----------------
Step 3: Transform - Type conversions, derived columns, and table splitting.
"""

import pandas as pd


def transform_data(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """
    Transform cleaned data into database-ready table DataFrames.

    Transformations:
        - Parse InvoiceDate to datetime
        - Compute TotalPrice = Quantity × UnitPrice
        - Split into normalized tables: transactions, products, sales

    Args:
        df: Cleaned DataFrame.

    Returns:
        Dict with keys: 'transactions', 'products', 'sales'
    """
    print(f"\n[TRANSFORM] Transforming {len(df):,} rows …")

    # --- Parse date ---
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["Year"]  = df["InvoiceDate"].dt.year
    df["Month"] = df["InvoiceDate"].dt.month

    # --- Derived column ---
    df["TotalPrice"] = (df["Quantity"] * df["UnitPrice"]).round(2)

    # ------------------------------------------------------------------ #
    #  Build normalized tables
    # ------------------------------------------------------------------ #

    # TRANSACTIONS table  (one row per invoice)
    transactions = (
        df[["InvoiceNo", "InvoiceDate", "CustomerID", "Country"]]
        .drop_duplicates(subset=["InvoiceNo"])
        .rename(columns={
            "InvoiceNo":   "invoice_no",
            "InvoiceDate": "invoice_date",
            "CustomerID":  "customer_id",
            "Country":     "country",
        })
        .reset_index(drop=True)
    )

    # PRODUCTS table  (one row per stock code)
    products = (
        df[["StockCode", "Description"]]
        .drop_duplicates(subset=["StockCode"])
        .rename(columns={
            "StockCode":   "stock_code",
            "Description": "description",
        })
        .reset_index(drop=True)
    )

    # SALES table  (line items)
    sales = (
        df[["InvoiceNo", "StockCode", "Quantity", "UnitPrice", "TotalPrice"]]
        .rename(columns={
            "InvoiceNo":  "invoice_no",
            "StockCode":  "stock_code",
            "Quantity":   "quantity",
            "UnitPrice":  "unit_price",
            "TotalPrice": "total_price",
        })
        .reset_index(drop=True)
    )

    print(f"[TRANSFORM] transactions : {len(transactions):,} rows")
    print(f"[TRANSFORM] products     : {len(products):,} rows")
    print(f"[TRANSFORM] sales        : {len(sales):,} rows")
    print("[TRANSFORM] ✅ Transformation complete")

    return {
        "transactions": transactions,
        "products":     products,
        "sales":        sales,
    }
