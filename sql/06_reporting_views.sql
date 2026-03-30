/*
Purpose:
    Create reporting-ready SQL views for the Olist e-commerce project.

Why this file exists:
    Raw analysis queries are useful for exploration, but dashboards and reporting
    tools work better with clean summary views. These views create reusable,
    business-friendly reporting layers for Power BI and future Python analysis.

How this file is structured:
    1. Monthly sales summary
    2. Category sales summary
    3. Delivery performance summary
*/

USE olist_ecommerce;

/* ==========================================================================
   1. Monthly Sales Summary
   ========================================================================== */

DROP VIEW IF EXISTS vw_monthly_sales_summary;

CREATE VIEW vw_monthly_sales_summary AS
SELECT
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS order_month,
    COUNT(DISTINCT o.order_id) AS total_orders,
    COUNT(DISTINCT c.customer_unique_id) AS unique_customers,
    ROUND(SUM(oi.price), 2) AS total_item_sales,
    ROUND(SUM(oi.freight_value), 2) AS total_freight_value,
    ROUND(SUM(oi.price) / COUNT(DISTINCT o.order_id), 2) AS average_order_value
FROM orders o
JOIN customers c
    ON o.customer_id = c.customer_id
JOIN order_items oi
    ON o.order_id = oi.order_id
GROUP BY DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m')
ORDER BY order_month;

/* ==========================================================================
   2. Category Sales Summary
   ========================================================================== */

DROP VIEW IF EXISTS vw_category_sales_summary;

CREATE VIEW vw_category_sales_summary AS
SELECT
    COALESCE(pct.product_category_name_english, p.product_category_name) AS product_category,
    COUNT(*) AS items_sold,
    ROUND(SUM(oi.price), 2) AS total_sales,
    ROUND(AVG(oi.price), 2) AS average_item_price
FROM order_items oi
JOIN products p
    ON oi.product_id = p.product_id
LEFT JOIN product_category_translation pct
    ON p.product_category_name = pct.product_category_name
GROUP BY COALESCE(pct.product_category_name_english, p.product_category_name)
ORDER BY total_sales DESC;

/* ==========================================================================
   3. Delivery Performance Summary
   ========================================================================== */

DROP VIEW IF EXISTS vw_delivery_performance_summary;

CREATE VIEW vw_delivery_performance_summary AS
SELECT
    DATE_FORMAT(order_purchase_timestamp, '%Y-%m') AS order_month,
    COUNT(*) AS delivered_orders,
    SUM(
        CASE
            WHEN order_delivered_customer_date > order_estimated_delivery_date THEN 1
            ELSE 0
        END
    ) AS delayed_orders,
    ROUND(
        100 * SUM(
            CASE
                WHEN order_delivered_customer_date > order_estimated_delivery_date THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS delayed_order_pct,
    ROUND(
        AVG(TIMESTAMPDIFF(DAY, order_purchase_timestamp, order_delivered_customer_date)),
        2
    ) AS avg_delivery_days
FROM orders
WHERE order_status = 'delivered'
  AND order_purchase_timestamp IS NOT NULL
  AND order_delivered_customer_date IS NOT NULL
  AND order_estimated_delivery_date IS NOT NULL
GROUP BY DATE_FORMAT(order_purchase_timestamp, '%Y-%m')
ORDER BY order_month;

/* ==========================================================================
   4. Seller Performance Summary
   ========================================================================== */

DROP VIEW IF EXISTS vw_seller_performance_summary;

CREATE VIEW vw_seller_performance_summary AS
SELECT
    oi.seller_id,
    s.seller_state,
    COUNT(*) AS items_sold,
    COUNT(DISTINCT oi.order_id) AS total_orders,
    ROUND(SUM(oi.price), 2) AS total_sales,
    ROUND(SUM(oi.freight_value), 2) AS total_freight_value,
    ROUND(AVG(oi.price), 2) AS average_item_price
FROM order_items oi
JOIN sellers s
    ON oi.seller_id = s.seller_id
GROUP BY oi.seller_id, s.seller_state
ORDER BY total_sales DESC;

/* ==========================================================================
   5. Payment Summary
   ========================================================================== */

DROP VIEW IF EXISTS vw_payment_summary;

CREATE VIEW vw_payment_summary AS
SELECT
    payment_type,
    payment_installments,
    COUNT(*) AS payment_count,
    ROUND(SUM(payment_value), 2) AS total_payment_value,
    ROUND(AVG(payment_value), 2) AS average_payment_value
FROM payments
GROUP BY payment_type, payment_installments
ORDER BY payment_type, payment_installments;

/* ==========================================================================
   6. Review Summary
   ========================================================================== */

DROP VIEW IF EXISTS vw_review_summary;

CREATE VIEW vw_review_summary AS
SELECT
    CASE
        WHEN o.order_status = 'delivered'
             AND o.order_delivered_customer_date IS NOT NULL
             AND o.order_estimated_delivery_date IS NOT NULL
             AND o.order_delivered_customer_date > o.order_estimated_delivery_date
        THEN 'delayed'
        WHEN o.order_status = 'delivered'
             AND o.order_delivered_customer_date IS NOT NULL
             AND o.order_estimated_delivery_date IS NOT NULL
             AND o.order_delivered_customer_date <= o.order_estimated_delivery_date
        THEN 'on_time'
        ELSE 'not_applicable'
    END AS delivery_status,
    r.review_score,
    COUNT(*) AS review_count,
    ROUND(AVG(r.review_score), 2) AS average_review_score
FROM reviews r
JOIN orders o
    ON r.order_id = o.order_id
GROUP BY
    CASE
        WHEN o.order_status = 'delivered'
             AND o.order_delivered_customer_date IS NOT NULL
             AND o.order_estimated_delivery_date IS NOT NULL
             AND o.order_delivered_customer_date > o.order_estimated_delivery_date
        THEN 'delayed'
        WHEN o.order_status = 'delivered'
             AND o.order_delivered_customer_date IS NOT NULL
             AND o.order_estimated_delivery_date IS NOT NULL
             AND o.order_delivered_customer_date <= o.order_estimated_delivery_date
        THEN 'on_time'
        ELSE 'not_applicable'
    END,
    r.review_score
ORDER BY delivery_status, review_score;

/* ==========================================================================
   7. Customer Regional Summary
   ========================================================================== */

DROP VIEW IF EXISTS vw_customer_regional_summary;

CREATE VIEW vw_customer_regional_summary AS
SELECT
    c.customer_state,
    c.customer_city,
    COUNT(DISTINCT o.order_id) AS total_orders,
    COUNT(DISTINCT c.customer_unique_id) AS unique_customers,
    ROUND(SUM(oi.price), 2) AS total_sales,
    ROUND(SUM(oi.freight_value), 2) AS total_freight_value,
    ROUND(SUM(oi.price) / COUNT(DISTINCT o.order_id), 2) AS average_order_value
FROM customers c
JOIN orders o
    ON c.customer_id = o.customer_id
JOIN order_items oi
    ON o.order_id = oi.order_id
GROUP BY c.customer_state, c.customer_city
ORDER BY total_sales DESC;