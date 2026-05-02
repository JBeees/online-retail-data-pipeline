-- db/schema.sql
-- PostgreSQL schema for the Retail Data Engineering project
-- Run this once to set up tables before loading data.

-- ============================================================
-- Drop tables in reverse dependency order (for re-runs)
-- ============================================================
DROP TABLE IF EXISTS sales        CASCADE;
DROP TABLE IF EXISTS transactions CASCADE;
DROP TABLE IF EXISTS products     CASCADE;

-- ============================================================
-- PRODUCTS
-- ============================================================
CREATE TABLE products (
    stock_code  VARCHAR(20)  PRIMARY KEY,
    description TEXT         NOT NULL
);

-- ============================================================
-- TRANSACTIONS  (one row per invoice)
-- ============================================================
CREATE TABLE transactions (
    invoice_no   VARCHAR(20)  PRIMARY KEY,
    invoice_date TIMESTAMP    NOT NULL,
    customer_id  VARCHAR(20),
    country      VARCHAR(100) NOT NULL
);

-- ============================================================
-- SALES  (line items — many per invoice)
-- ============================================================
CREATE TABLE sales (
    id          SERIAL       PRIMARY KEY,
    invoice_no  VARCHAR(20)  NOT NULL REFERENCES transactions(invoice_no),
    stock_code  VARCHAR(20)  NOT NULL REFERENCES products(stock_code),
    quantity    INTEGER      NOT NULL CHECK (quantity > 0),
    unit_price  NUMERIC(10,2) NOT NULL CHECK (unit_price > 0),
    total_price NUMERIC(12,2) GENERATED ALWAYS AS (quantity * unit_price) STORED
);

-- ============================================================
-- Indexes for analytics query performance
-- ============================================================
CREATE INDEX idx_transactions_country      ON transactions(country);
CREATE INDEX idx_transactions_invoice_date ON transactions(invoice_date);
CREATE INDEX idx_sales_invoice_no          ON sales(invoice_no);
CREATE INDEX idx_sales_stock_code          ON sales(stock_code);
