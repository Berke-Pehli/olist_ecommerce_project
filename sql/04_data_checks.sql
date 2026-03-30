/*
Purpose:
    Run basic validation checks after loading the Olist CSV data into MySQL.

Why this file exists:
    Loading data successfully is not enough. We also need to confirm row counts,
    primary/foreign key behavior, and basic dataset consistency before starting
    analysis.

Usage:
    Run these queries after importing the core CSV files into the database.
*/

USE olist_ecommerce;

/* --------------------------------------------------------------------------
   1. Row counts for each loaded table
-------------------------------------------------------------------------- */
SELECT 'customers' AS table_name, COUNT(*) AS row_count FROM customers
UNION ALL
SELECT 'products', COUNT(*) FROM products
UNION ALL
SELECT 'sellers', COUNT(*) FROM sellers
UNION ALL
SELECT 'product_category_translation', COUNT(*) FROM product_category_translation
UNION ALL
SELECT 'orders', COUNT(*) FROM orders
UNION ALL
SELECT 'order_items', COUNT(*) FROM order_items
UNION ALL
SELECT 'payments', COUNT(*) FROM payments
UNION ALL
SELECT 'reviews', COUNT(*) FROM reviews;

/* --------------------------------------------------------------------------
   2. Quick preview samples
-------------------------------------------------------------------------- */
SELECT * FROM customers LIMIT 5;
SELECT * FROM orders LIMIT 5;
SELECT * FROM order_items LIMIT 5;
SELECT * FROM payments LIMIT 5;
SELECT * FROM reviews LIMIT 5;

/* --------------------------------------------------------------------------
   3. Check for NULLs in important key columns
-------------------------------------------------------------------------- */
SELECT COUNT(*) AS null_customer_ids
FROM customers
WHERE customer_id IS NULL;

SELECT COUNT(*) AS null_order_ids
FROM orders
WHERE order_id IS NULL;

SELECT COUNT(*) AS null_order_item_keys
FROM order_items
WHERE order_id IS NULL
   OR order_item_id IS NULL;

SELECT COUNT(*) AS null_payment_keys
FROM payments
WHERE order_id IS NULL
   OR payment_sequential IS NULL;

SELECT COUNT(*) AS null_review_ids
FROM reviews
WHERE review_id IS NULL;

/* --------------------------------------------------------------------------
   4. Check duplicate risk for supposed primary/composite keys
-------------------------------------------------------------------------- */
SELECT customer_id, COUNT(*) AS cnt
FROM customers
GROUP BY customer_id
HAVING COUNT(*) > 1;

SELECT order_id, COUNT(*) AS cnt
FROM orders
GROUP BY order_id
HAVING COUNT(*) > 1;

SELECT order_id, order_item_id, COUNT(*) AS cnt
FROM order_items
GROUP BY order_id, order_item_id
HAVING COUNT(*) > 1;

SELECT order_id, payment_sequential, COUNT(*) AS cnt
FROM payments
GROUP BY order_id, payment_sequential
HAVING COUNT(*) > 1;

SELECT review_id, COUNT(*) AS cnt
FROM reviews
GROUP BY review_id
HAVING COUNT(*) > 1;

/* --------------------------------------------------------------------------
   5. Foreign key consistency checks via LEFT JOIN anti-joins
   These should ideally return 0 rows.
-------------------------------------------------------------------------- */
SELECT COUNT(*) AS orders_without_customers
FROM orders o
LEFT JOIN customers c
    ON o.customer_id = c.customer_id
WHERE c.customer_id IS NULL;

SELECT COUNT(*) AS order_items_without_orders
FROM order_items oi
LEFT JOIN orders o
    ON oi.order_id = o.order_id
WHERE o.order_id IS NULL;

SELECT COUNT(*) AS order_items_without_products
FROM order_items oi
LEFT JOIN products p
    ON oi.product_id = p.product_id
WHERE p.product_id IS NULL;

SELECT COUNT(*) AS order_items_without_sellers
FROM order_items oi
LEFT JOIN sellers s
    ON oi.seller_id = s.seller_id
WHERE s.seller_id IS NULL;

SELECT COUNT(*) AS payments_without_orders
FROM payments p
LEFT JOIN orders o
    ON p.order_id = o.order_id
WHERE o.order_id IS NULL;

SELECT COUNT(*) AS reviews_without_orders
FROM reviews r
LEFT JOIN orders o
    ON r.order_id = o.order_id
WHERE o.order_id IS NULL;