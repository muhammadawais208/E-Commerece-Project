-- ==========================================================
-- E-Commerce Management System - Database Indexes
-- ==========================================================

USE ecommerce_management;

-- 1. Users Table
-- Frequent login queries will search by email
CREATE INDEX idx_users_email ON users(email);

-- 2. Products Table
-- Searching for products by name and SKU
CREATE INDEX idx_products_name ON products(name);
CREATE INDEX idx_products_sku ON products(sku);
-- Filtering products by category
CREATE INDEX idx_products_category ON products(category_id);

-- 3. Orders Table
-- Fetching orders by user
CREATE INDEX idx_orders_user ON orders(user_id);
-- Reporting queries filtering by date
CREATE INDEX idx_orders_date ON orders(order_date);
-- Filtering by status
CREATE INDEX idx_orders_status ON orders(status);

-- 4. Order_Items Table
-- Joining order items with orders
CREATE INDEX idx_order_items_order ON order_items(order_id);
-- Checking which orders contain a specific product
CREATE INDEX idx_order_items_product ON order_items(product_id);

-- 5. Payments Table
-- Finding a payment by order
CREATE INDEX idx_payments_order ON payments(order_id);
-- Looking up by transaction reference
CREATE INDEX idx_payments_transaction ON payments(transaction_reference);

-- 6. Reviews Table
-- Fetching all reviews for a product
CREATE INDEX idx_reviews_product ON reviews(product_id);
-- Fetching all reviews by a user
CREATE INDEX idx_reviews_user ON reviews(user_id);
