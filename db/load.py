"""
db/load.py
----------
Step 4: Load - Insert transformed DataFrames into PostgreSQL using SQLAlchemy.
"""

import os
from sqlalchemy import create_engine, text
import pandas as pd
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))


# ------------------------------------------------------------------ #
#  Connection helper
# ------------------------------------------------------------------ #

def get_engine():
    """
    Build a SQLAlchemy engine from environment variables (or defaults).
    """
    host     = os.getenv("DB_HOST")
    port     = os.getenv("DB_PORT")
    name     = os.getenv("DB_NAME")
    user     = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")

    url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{name}"
    return create_engine(url, echo=False)

# ------------------------------------------------------------------ #
#  Schema initializer
# ------------------------------------------------------------------ #

def init_schema(engine) -> None:
    """Drop and recreate all tables from db/schema.sql."""
    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    with open(schema_path) as f:
        ddl = f.read()

    with engine.begin() as conn:
        conn.execute(text(ddl))

    print("[LOAD] ✅ Schema initialized")


# ------------------------------------------------------------------ #
#  Bulk loaders
# ------------------------------------------------------------------ #

def _load_table(df: pd.DataFrame, table: str, engine, chunksize: int = 5_000) -> None:
    df.to_sql(
        name=table,
        con=engine,
        if_exists="append",
        index=False,
        chunksize=chunksize,
        method="multi",
    )
    print(f"[LOAD] Inserted {len(df):,} rows into '{table}'")


def load_all(tables: dict[str, pd.DataFrame], engine=None) -> None:
    """
    Load all normalized tables into PostgreSQL.

    Args:
        tables: Dict returned by transform.transform_data()
        engine: SQLAlchemy engine (created automatically if None)
    """
    if engine is None:
        engine = get_engine()

    print("\n[LOAD] Starting database load …")
    init_schema(engine)

    # Order matters — respect FK constraints
    _load_table(tables["products"],     "products",     engine)
    _load_table(tables["transactions"], "transactions", engine)

    # sales.total_price is a GENERATED column → drop before insert
    sales_df = tables["sales"].drop(columns=["total_price"], errors="ignore")
    _load_table(sales_df, "sales", engine)

    print("[LOAD] ✅ All tables loaded successfully")
