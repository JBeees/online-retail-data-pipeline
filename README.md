# Retail Data Engineering Pipeline

An end-to-end ETL pipeline built on the Online Retail Transaction dataset from Kaggle. Raw transactional CSV data gets cleaned, normalized, loaded into PostgreSQL, and turned into business insights through SQL queries and charts.

## What it does

Takes messy retail transaction data — cancellations, missing values, zero prices, duplicates and all — and runs it through a pipeline that produces a clean, queryable database with three normalized tables.

```
CSV file → clean → transform → PostgreSQL → analytics + charts
```

## Project structure

```
retail_pipeline/
├── data/                     # put your CSV here (gitignored)
├── etl/
│   ├── extract.py            # load raw CSV
│   ├── clean.py              # remove cancellations, nulls, duplicates
│   └── transform.py          # type casting, TotalPrice, split into tables
├── db/
│   ├── schema.sql            # PostgreSQL DDL
│   └── load.py               # insert into database
├── analytics/
│   └── queries.sql           # business insight queries
├── dashboard/
│   └── dashboard.py          # generates charts as PNG
├── docker/
│   ├── docker-compose.yml    # PostgreSQL + pgAdmin
│   └── init.sql
├── pipeline.py               # run everything from here
├── .env                      # your credentials (gitignored)
├── .env.example              # copy this to .env
└── requirements.txt
```

## Setup

### 1. Get the dataset

Download from [Kaggle](https://www.kaggle.com/datasets/thedevastator/online-retail-transaction-data) and place it at:
```
data/online_retail.csv
```

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env` with your preferred credentials (or leave the defaults).

### 3. Start the database

```bash
docker-compose -f docker/docker-compose.yml up -d
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the pipeline

```bash
python pipeline.py
```

Takes around 40–60 seconds depending on your machine.

### 6. Generate charts

```bash
python dashboard/dashboard.py
```

Charts are saved to `dashboard/output/`.

## Database schema

```
products     → stock_code, description
transactions → invoice_no, invoice_date, customer_id, country
sales        → invoice_no, stock_code, quantity, unit_price, total_price
```

Foreign keys and indexes are set up on the columns most commonly used in queries.

## Analytics included

- Revenue per country
- Top 10 products by revenue
- Monthly sales trend
- Top customers by lifetime value
- Average order value per country
- Products with no sales (data quality check)

## Tech stack

- Python, Pandas, SQLAlchemy
- PostgreSQL 16
- Docker, pgAdmin
- Matplotlib, Seaborn