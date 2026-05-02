-- analytics/queries.sql
-- Business insight queries for the Retail pipeline.
-- Run these in psql, pgAdmin, or via SQLAlchemy after the pipeline finishes.

-- ============================================================
-- 1. REVENUE PER COUNTRY  (top 10)
-- ============================================================
SELECT
    t.country,
    COUNT(DISTINCT t.invoice_no)          AS total_invoices,
    SUM(s.total_price)                    AS total_revenue,
    ROUND(AVG(s.total_price), 2)          AS avg_order_value
FROM transactions t
JOIN sales s ON s.invoice_no = t.invoice_no
GROUP BY t.country
ORDER BY total_revenue DESC
LIMIT 10;


-- ============================================================
-- 2. TOP 10 BEST-SELLING PRODUCTS  (by revenue)
-- ============================================================
SELECT
    p.stock_code,
    p.description,
    SUM(s.quantity)                       AS units_sold,
    SUM(s.total_price)                    AS total_revenue
FROM products p
JOIN sales s ON s.stock_code = p.stock_code
GROUP BY p.stock_code, p.description
ORDER BY total_revenue DESC
LIMIT 10;


-- ============================================================
-- 3. MONTHLY SALES TREND
-- ============================================================
SELECT
    DATE_TRUNC('month', t.invoice_date)   AS month,
    COUNT(DISTINCT t.invoice_no)          AS invoices,
    SUM(s.quantity)                       AS units_sold,
    ROUND(SUM(s.total_price)::numeric, 2) AS revenue
FROM transactions t
JOIN sales s ON s.invoice_no = t.invoice_no
GROUP BY month
ORDER BY month;


-- ============================================================
-- 4. TOP CUSTOMERS BY SPENDING
-- ============================================================
SELECT
    t.customer_id,
    t.country,
    COUNT(DISTINCT t.invoice_no)          AS orders,
    SUM(s.total_price)                    AS lifetime_value
FROM transactions t
JOIN sales s ON s.invoice_no = t.invoice_no
WHERE t.customer_id IS NOT NULL
GROUP BY t.customer_id, t.country
ORDER BY lifetime_value DESC
LIMIT 20;


-- ============================================================
-- 5. AVERAGE ORDER VALUE PER COUNTRY
-- ============================================================
SELECT
    t.country,
    ROUND(AVG(order_total.revenue)::numeric, 2) AS avg_order_value
FROM transactions t
JOIN (
    SELECT invoice_no, SUM(total_price) AS revenue
    FROM sales
    GROUP BY invoice_no
) order_total ON order_total.invoice_no = t.invoice_no
GROUP BY t.country
ORDER BY avg_order_value DESC;


-- ============================================================
-- 6. PRODUCTS NEVER SOLD  (data quality check)
-- ============================================================
SELECT p.stock_code, p.description
FROM products p
LEFT JOIN sales s ON s.stock_code = p.stock_code
WHERE s.stock_code IS NULL;
