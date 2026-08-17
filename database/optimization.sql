-- ==========================================================
-- E-Commerce Management System - Optimization Queries
-- ==========================================================

USE ecommerce_management;

-- This script contains queries to demonstrate performance optimization using EXPLAIN

-- Query 1: Find products with a specific category and price range (Unoptimized vs Optimized)
-- Before indexing `category_id` and `price`, this query might do a full table scan.
-- The composite index helps optimize this specific reporting query.
CREATE INDEX idx_products_cat_price ON products(category_id, price);

EXPLAIN 
SELECT p.id, p.name, p.price, c.name AS category_name
FROM products p
JOIN categories c ON p.category_id = c.id
WHERE p.category_id = 1 AND p.price BETWEEN 10.00 AND 50.00;


-- Query 2: Get the total sales per month for the current year
-- A common mistake is using YEAR() and MONTH() functions on the indexed column,
-- which prevents MySQL from using the index (idx_orders_date).

-- Bad Query (Full table scan likely because function prevents index usage)
EXPLAIN 
SELECT YEAR(order_date) AS sales_year, MONTH(order_date) AS sales_month, SUM(total_amount) AS revenue
FROM orders
WHERE status = 'DELIVERED' 
  AND YEAR(order_date) = 2026
GROUP BY YEAR(order_date), MONTH(order_date);

-- Good Query (Uses index for range scan)
EXPLAIN 
SELECT YEAR(order_date) AS sales_year, MONTH(order_date) AS sales_month, SUM(total_amount) AS revenue
FROM orders
WHERE status = 'DELIVERED'
  AND order_date >= '2026-01-01 00:00:00' AND order_date < '2027-01-01 00:00:00'
GROUP BY YEAR(order_date), MONTH(order_date);


-- Query 3: Finding Top 5 Best-Selling Products
-- Using proper joins and aggregation
EXPLAIN
SELECT p.name, SUM(oi.quantity) as total_sold
FROM order_items oi
JOIN products p ON oi.product_id = p.id
JOIN orders o ON oi.order_id = o.id
WHERE o.status != 'CANCELLED'
GROUP BY p.id, p.name
ORDER BY total_sold DESC
LIMIT 5;
