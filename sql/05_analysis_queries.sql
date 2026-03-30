/*
Purpose:
    Store business analysis queries for the Olist e-commerce project.

Why this file exists:
    These queries answer key business questions about orders, sales, sellers,
    customers, delivery performance, payments, and reviews.

How this file is structured:
    Section A - Basic business overview
    Section B - Sales and order trends
    Section C - Product and category performance
    Section D - Seller performance
    Section E - Delivery and delay analysis
    Section F - Payment analysis
    Section G - Review and satisfaction analysis
*/

USE olist_ecommerce;

/* ==========================================================================
   Section A - Basic Business Overview
   ========================================================================== */

/* 1. Total number of orders */
SELECT COUNT(*) AS total_orders
FROM orders;

/* 2. Total number of unique customers based on customer_unique_id */
SELECT COUNT(DISTINCT customer_unique_id) AS total_unique_customers
FROM customers;

/* 3. Total number of sellers */
SELECT COUNT(*) AS total_sellers
FROM sellers;

/* 4. Total number of order items */
SELECT COUNT(*) AS total_order_items
FROM order_items;

/* 5. Total sales value based on item prices only */
SELECT ROUND(SUM(price), 2) AS total_item_sales
FROM order_items;

/* 6. Total freight value */
SELECT ROUND(SUM(freight_value), 2) AS total_freight_value
FROM order_items;

/* 7. Average item price */
SELECT ROUND(AVG(price), 2) AS average_item_price
FROM order_items;

/* 8. Average freight value */
SELECT ROUND(AVG(freight_value), 2) AS average_freight_value
FROM order_items;

/* 9. Order count by order status */
SELECT
    order_status,
    COUNT(*) AS order_count
FROM orders
GROUP BY order_status
ORDER BY order_count DESC;

/* 10. Average review score */
SELECT ROUND(AVG(review_score), 2) AS average_review_score
FROM reviews;

/* ==========================================================================
   Section B - Sales and Order Trends
   ========================================================================== */

/* 11. Monthly order volume based on purchase timestamp */
SELECT
    DATE_FORMAT(order_purchase_timestamp, '%Y-%m') AS order_month,
    COUNT(*) AS total_orders
FROM orders
GROUP BY DATE_FORMAT(order_purchase_timestamp, '%Y-%m')
ORDER BY order_month;

/* 12. Monthly sales value based on item prices */
SELECT
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS order_month,
    ROUND(SUM(oi.price), 2) AS total_item_sales
FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
GROUP BY DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m')
ORDER BY order_month;

/* 13. Monthly freight value */
SELECT
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS order_month,
    ROUND(SUM(oi.freight_value), 2) AS total_freight_value
FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
GROUP BY DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m')
ORDER BY order_month;

/* 14. Monthly average order value based on item prices only */
SELECT
    monthly_orders.order_month,
    ROUND(monthly_sales.total_item_sales / monthly_orders.total_orders, 2) AS average_order_value
FROM
    (
        SELECT
            DATE_FORMAT(order_purchase_timestamp, '%Y-%m') AS order_month,
            COUNT(DISTINCT order_id) AS total_orders
        FROM orders
        GROUP BY DATE_FORMAT(order_purchase_timestamp, '%Y-%m')
    ) AS monthly_orders
JOIN
    (
        SELECT
            DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS order_month,
            SUM(oi.price) AS total_item_sales
        FROM orders o
        JOIN order_items oi
            ON o.order_id = oi.order_id
        GROUP BY DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m')
    ) AS monthly_sales
    ON monthly_orders.order_month = monthly_sales.order_month
ORDER BY monthly_orders.order_month;

/* 15. Monthly number of unique customers placing orders */
SELECT
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS order_month,
    COUNT(DISTINCT c.customer_unique_id) AS unique_customers
FROM orders o
JOIN customers c
    ON o.customer_id = c.customer_id
GROUP BY DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m')
ORDER BY order_month;

/* ==========================================================================
   Section C - Product and Category Performance
   ========================================================================== */

/* 16. Top product categories by number of items sold */
SELECT
    COALESCE(pct.product_category_name_english, p.product_category_name) AS product_category,
    COUNT(*) AS items_sold
FROM order_items oi
JOIN products p
    ON oi.product_id = p.product_id
LEFT JOIN product_category_translation pct
    ON p.product_category_name = pct.product_category_name
GROUP BY COALESCE(pct.product_category_name_english, p.product_category_name)
ORDER BY items_sold DESC
LIMIT 10;

/* 17. Top product categories by total sales value */
SELECT
    COALESCE(pct.product_category_name_english, p.product_category_name) AS product_category,
    ROUND(SUM(oi.price), 2) AS total_sales
FROM order_items oi
JOIN products p
    ON oi.product_id = p.product_id
LEFT JOIN product_category_translation pct
    ON p.product_category_name = pct.product_category_name
GROUP BY COALESCE(pct.product_category_name_english, p.product_category_name)
ORDER BY total_sales DESC
LIMIT 10;

/* 18. Top product categories by average item price */
SELECT
    COALESCE(pct.product_category_name_english, p.product_category_name) AS product_category,
    ROUND(AVG(oi.price), 2) AS average_item_price,
    COUNT(*) AS items_sold
FROM order_items oi
JOIN products p
    ON oi.product_id = p.product_id
LEFT JOIN product_category_translation pct
    ON p.product_category_name = pct.product_category_name
GROUP BY COALESCE(pct.product_category_name_english, p.product_category_name)
HAVING COUNT(*) >= 100
ORDER BY average_item_price DESC
LIMIT 10;

/* 19. Top individual products by number of order items */
SELECT
    oi.product_id,
    COUNT(*) AS items_sold
FROM order_items oi
GROUP BY oi.product_id
ORDER BY items_sold DESC
LIMIT 10;

/* 20. Product category coverage in the products table */
SELECT
    COUNT(*) AS total_products,
    COUNT(product_category_name) AS products_with_category,
    COUNT(*) - COUNT(product_category_name) AS products_without_category
FROM products;

/* ==========================================================================
   Section D - Seller Performance
   ========================================================================== */

/* 21. Top sellers by number of items sold */
SELECT
    oi.seller_id,
    COUNT(*) AS items_sold
FROM order_items oi
GROUP BY oi.seller_id
ORDER BY items_sold DESC
LIMIT 10;

/* 22. Top sellers by total sales value */
SELECT
    oi.seller_id,
    ROUND(SUM(oi.price), 2) AS total_sales
FROM order_items oi
GROUP BY oi.seller_id
ORDER BY total_sales DESC
LIMIT 10;

/* 23. Top sellers by total freight value */
SELECT
    oi.seller_id,
    ROUND(SUM(oi.freight_value), 2) AS total_freight_value
FROM order_items oi
GROUP BY oi.seller_id
ORDER BY total_freight_value DESC
LIMIT 10;

/* 24. Sellers with the highest average item price (minimum 50 items sold) */
SELECT
    oi.seller_id,
    ROUND(AVG(oi.price), 2) AS average_item_price,
    COUNT(*) AS items_sold
FROM order_items oi
GROUP BY oi.seller_id
HAVING COUNT(*) >= 50
ORDER BY average_item_price DESC
LIMIT 10;

/* 25. Seller geographic distribution by state */
SELECT
    seller_state,
    COUNT(*) AS seller_count
FROM sellers
GROUP BY seller_state
ORDER BY seller_count DESC;

/* ==========================================================================
   Section E - Delivery and Delay Analysis
   ========================================================================== */

/* 26. Overall delivery delay rate for delivered orders */
SELECT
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
    ) AS delayed_order_pct
FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL
  AND order_estimated_delivery_date IS NOT NULL;

/* 27. Monthly delivery delay rate for delivered orders */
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
    ) AS delayed_order_pct
FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL
  AND order_estimated_delivery_date IS NOT NULL
GROUP BY DATE_FORMAT(order_purchase_timestamp, '%Y-%m')
ORDER BY order_month;

/* 28. Average actual delivery time in days for delivered orders */
SELECT
    ROUND(
        AVG(TIMESTAMPDIFF(DAY, order_purchase_timestamp, order_delivered_customer_date)),
        2
    ) AS avg_delivery_days
FROM orders
WHERE order_status = 'delivered'
  AND order_purchase_timestamp IS NOT NULL
  AND order_delivered_customer_date IS NOT NULL;

/* 29. Average delivery delay in days for delayed delivered orders only */
SELECT
    ROUND(
        AVG(TIMESTAMPDIFF(DAY, order_estimated_delivery_date, order_delivered_customer_date)),
        2
    ) AS avg_delay_days
FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL
  AND order_estimated_delivery_date IS NOT NULL
  AND order_delivered_customer_date > order_estimated_delivery_date;

/* 30. Delay rate by seller state */
SELECT
    s.seller_state,
    COUNT(DISTINCT oi.order_id) AS delivered_orders,
    SUM(
        CASE
            WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date THEN 1
            ELSE 0
        END
    ) AS delayed_orders,
    ROUND(
        100 * SUM(
            CASE
                WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date THEN 1
                ELSE 0
            END
        ) / COUNT(DISTINCT oi.order_id),
        2
    ) AS delayed_order_pct
FROM order_items oi
JOIN orders o
    ON oi.order_id = o.order_id
JOIN sellers s
    ON oi.seller_id = s.seller_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
  AND o.order_estimated_delivery_date IS NOT NULL
GROUP BY s.seller_state
HAVING COUNT(DISTINCT oi.order_id) >= 100
ORDER BY delayed_order_pct DESC;

/* 31. Top product categories by delivery delay rate */
SELECT
    COALESCE(pct.product_category_name_english, p.product_category_name) AS product_category,
    COUNT(DISTINCT oi.order_id) AS delivered_orders,
    SUM(
        CASE
            WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date THEN 1
            ELSE 0
        END
    ) AS delayed_orders,
    ROUND(
        100 * SUM(
            CASE
                WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date THEN 1
                ELSE 0
            END
        ) / COUNT(DISTINCT oi.order_id),
        2
    ) AS delayed_order_pct
FROM order_items oi
JOIN orders o
    ON oi.order_id = o.order_id
JOIN products p
    ON oi.product_id = p.product_id
LEFT JOIN product_category_translation pct
    ON p.product_category_name = pct.product_category_name
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
  AND o.order_estimated_delivery_date IS NOT NULL
GROUP BY COALESCE(pct.product_category_name_english, p.product_category_name)
HAVING COUNT(DISTINCT oi.order_id) >= 100
ORDER BY delayed_order_pct DESC
LIMIT 10;

/* ==========================================================================
   Section F - Payment Analysis
   ========================================================================== */

/* 32. Payment type distribution */
SELECT
    payment_type,
    COUNT(*) AS payment_count
FROM payments
GROUP BY payment_type
ORDER BY payment_count DESC;

/* 33. Total payment value by payment type */
SELECT
    payment_type,
    ROUND(SUM(payment_value), 2) AS total_payment_value
FROM payments
GROUP BY payment_type
ORDER BY total_payment_value DESC;

/* 34. Average payment value by payment type */
SELECT
    payment_type,
    ROUND(AVG(payment_value), 2) AS average_payment_value
FROM payments
GROUP BY payment_type
ORDER BY average_payment_value DESC;

/* 35. Installment distribution */
SELECT
    payment_installments,
    COUNT(*) AS payment_count
FROM payments
GROUP BY payment_installments
ORDER BY payment_installments;

/* 36. Average payment value by installment count */
SELECT
    payment_installments,
    ROUND(AVG(payment_value), 2) AS average_payment_value,
    COUNT(*) AS payment_count
FROM payments
GROUP BY payment_installments
ORDER BY payment_installments;

/* ==========================================================================
   Section G - Review and Satisfaction Analysis
   ========================================================================== */

/* 37. Review score distribution */
SELECT
    review_score,
    COUNT(*) AS review_count
FROM reviews
GROUP BY review_score
ORDER BY review_score;

/* 38. Average review score by order status */
SELECT
    o.order_status,
    ROUND(AVG(r.review_score), 2) AS average_review_score,
    COUNT(*) AS review_count
FROM reviews r
JOIN orders o
    ON r.order_id = o.order_id
GROUP BY o.order_status
ORDER BY average_review_score DESC;

/* 39. Average review score for delayed vs on-time delivered orders */
SELECT
    CASE
        WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date THEN 'delayed'
        ELSE 'on_time'
    END AS delivery_status,
    ROUND(AVG(r.review_score), 2) AS average_review_score,
    COUNT(*) AS review_count
FROM reviews r
JOIN orders o
    ON r.order_id = o.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
  AND o.order_estimated_delivery_date IS NOT NULL
GROUP BY
    CASE
        WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date THEN 'delayed'
        ELSE 'on_time'
    END;

/* 40. Average review score by product category */
SELECT
    COALESCE(pct.product_category_name_english, p.product_category_name) AS product_category,
    ROUND(AVG(r.review_score), 2) AS average_review_score,
    COUNT(DISTINCT r.review_row_id) AS review_count
FROM reviews r
JOIN orders o
    ON r.order_id = o.order_id
JOIN order_items oi
    ON o.order_id = oi.order_id
JOIN products p
    ON oi.product_id = p.product_id
LEFT JOIN product_category_translation pct
    ON p.product_category_name = pct.product_category_name
GROUP BY COALESCE(pct.product_category_name_english, p.product_category_name)
HAVING COUNT(DISTINCT r.review_row_id) >= 100
ORDER BY average_review_score ASC
LIMIT 10;

/* 41. Average review score by seller state */
SELECT
    s.seller_state,
    ROUND(AVG(r.review_score), 2) AS average_review_score,
    COUNT(DISTINCT r.review_row_id) AS review_count
FROM reviews r
JOIN orders o
    ON r.order_id = o.order_id
JOIN order_items oi
    ON o.order_id = oi.order_id
JOIN sellers s
    ON oi.seller_id = s.seller_id
GROUP BY s.seller_state
HAVING COUNT(DISTINCT r.review_row_id) >= 100
ORDER BY average_review_score ASC;