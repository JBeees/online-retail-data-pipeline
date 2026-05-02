"""
dashboard/dashboard.py
----------------------
Generates and saves 4 analytical charts from the PostgreSQL database.
Output PNGs are written to dashboard/output/.
"""

import os
import sys

import matplotlib
matplotlib.use("Agg")          # headless rendering
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import pandas as pd
from sqlalchemy import text

# Allow imports from project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from db.load import get_engine

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams["figure.dpi"] = 120


# ------------------------------------------------------------------ #
#  Helpers
# ------------------------------------------------------------------ #

def query(engine, sql: str) -> pd.DataFrame:
    with engine.connect() as conn:
        return pd.read_sql(text(sql), conn)


def save(fig, name: str):
    path = os.path.join(OUTPUT_DIR, name)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"[DASHBOARD] Saved → {path}")


# ------------------------------------------------------------------ #
#  Charts
# ------------------------------------------------------------------ #

def chart_revenue_by_country(engine):
    df = query(engine, """
        SELECT t.country, ROUND(SUM(s.total_price)::numeric, 2) AS revenue
        FROM transactions t JOIN sales s ON s.invoice_no = t.invoice_no
        GROUP BY t.country ORDER BY revenue DESC LIMIT 10
    """)

    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.barh(df["country"][::-1], df["revenue"][::-1], color=sns.color_palette("muted", 10))
    ax.set_xlabel("Total Revenue (£)")
    ax.set_title("Top 10 Countries by Revenue", fontsize=14, fontweight="bold")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:,.0f}"))
    for bar, val in zip(bars, df["revenue"][::-1]):
        ax.text(bar.get_width() + 1000, bar.get_y() + bar.get_height() / 2,
                f"£{val:,.0f}", va="center", fontsize=8)
    save(fig, "01_revenue_by_country.png")


def chart_top_products(engine):
    df = query(engine, """
        SELECT p.description, SUM(s.quantity) AS units_sold, SUM(s.total_price) AS revenue
        FROM products p JOIN sales s ON s.stock_code = p.stock_code
        GROUP BY p.description ORDER BY revenue DESC LIMIT 10
    """)
    df["description"] = df["description"].str[:40]   # truncate long names

    fig, ax = plt.subplots(figsize=(10, 5))
    sns.barplot(data=df, x="revenue", y="description", ax=ax, palette="Blues_d", order=df["description"])
    ax.set_xlabel("Total Revenue (£)")
    ax.set_ylabel("")
    ax.set_title("Top 10 Products by Revenue", fontsize=14, fontweight="bold")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:,.0f}"))
    save(fig, "02_top_products.png")


def chart_monthly_trend(engine):
    df = query(engine, """
        SELECT DATE_TRUNC('month', t.invoice_date) AS month,
               ROUND(SUM(s.total_price)::numeric, 2) AS revenue
        FROM transactions t JOIN sales s ON s.invoice_no = t.invoice_no
        GROUP BY month ORDER BY month
    """)
    df["month"] = pd.to_datetime(df["month"])

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(df["month"], df["revenue"], marker="o", linewidth=2, color="#4C72B0")
    ax.fill_between(df["month"], df["revenue"], alpha=0.15, color="#4C72B0")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue (£)")
    ax.set_title("Monthly Revenue Trend", fontsize=14, fontweight="bold")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:,.0f}"))
    fig.autofmt_xdate()
    save(fig, "03_monthly_trend.png")


def chart_orders_per_country(engine):
    df = query(engine, """
        SELECT country, COUNT(DISTINCT invoice_no) AS orders
        FROM transactions GROUP BY country ORDER BY orders DESC LIMIT 10
    """)

    fig, ax = plt.subplots(figsize=(8, 5))
    wedges, texts, autotexts = ax.pie(
        df["orders"], labels=df["country"], autopct="%1.1f%%",
        startangle=140, colors=sns.color_palette("pastel", len(df))
    )
    ax.set_title("Order Distribution by Country (Top 10)", fontsize=13, fontweight="bold")
    save(fig, "04_orders_by_country.png")


# ------------------------------------------------------------------ #
#  Main
# ------------------------------------------------------------------ #

if __name__ == "__main__":
    engine = get_engine()
    print("[DASHBOARD] Generating charts …")
    chart_revenue_by_country(engine)
    chart_top_products(engine)
    chart_monthly_trend(engine)
    chart_orders_per_country(engine)
    print(f"\n[DASHBOARD] ✅ All charts saved to {OUTPUT_DIR}/")
