/*
Purpose:
    Create the core relational tables for the Olist e-commerce project.

Why this file exists:
    This project uses MySQL as the main relational database. These tables store
    customers, orders, order items, products, sellers, payments, reviews, and
    product category translations in a structured format that supports:

    - SQL business analysis
    - Python data extraction and transformation
    - Power BI reporting
    - machine learning dataset creation later

Design notes:
    - The schema stays close to the source CSV structure for easier loading.
    - Primary keys and foreign keys are added to preserve relational integrity.
    - Composite primary keys are used where one column alone is not unique.
    - Monetary values use DECIMAL instead of FLOAT for better precision.
    - Timestamp-related fields use DATETIME.
*/

USE olist_ecommerce;

/* --------------------------------------------------------------------------
   Table: customers
   Purpose:
       Store customer identifiers and location fields.
   Notes:
       - customer_id is the order-linked customer key.
       - customer_unique_id identifies the real customer across multiple orders.
-------------------------------------------------------------------------- */
CREATE TABLE IF NOT EXISTS customers (
    customer_id VARCHAR(50) PRIMARY KEY,
    customer_unique_id VARCHAR(50) NOT NULL,
    customer_zip_code_prefix INT,
    customer_city VARCHAR(100),
    customer_state CHAR(2)
);

/* --------------------------------------------------------------------------
   Table: orders
   Purpose:
       Store the main order lifecycle information.
   Notes:
       - This is the central table of the project.
       - Delivery timestamps are critical for delivery analysis and ML target creation.
-------------------------------------------------------------------------- */
CREATE TABLE IF NOT EXISTS orders (
    order_id VARCHAR(50) PRIMARY KEY,
    customer_id VARCHAR(50) NOT NULL,
    order_status VARCHAR(50),
    order_purchase_timestamp DATETIME,
    order_approved_at DATETIME,
    order_delivered_carrier_date DATETIME,
    order_delivered_customer_date DATETIME,
    order_estimated_delivery_date DATETIME,
    CONSTRAINT fk_orders_customer
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

/* --------------------------------------------------------------------------
   Table: products
   Purpose:
       Store product-level descriptive and physical attributes.
   Notes:
       - Original source spelling is preserved for compatibility:
         product_name_lenght
         product_description_lenght
-------------------------------------------------------------------------- */
CREATE TABLE IF NOT EXISTS products (
    product_id VARCHAR(50) PRIMARY KEY,
    product_category_name VARCHAR(100),
    product_name_lenght INT,
    product_description_lenght INT,
    product_photos_qty INT,
    product_weight_g INT,
    product_length_cm INT,
    product_height_cm INT,
    product_width_cm INT
);

/* --------------------------------------------------------------------------
   Table: sellers
   Purpose:
       Store seller identifiers and seller location fields.
-------------------------------------------------------------------------- */
CREATE TABLE IF NOT EXISTS sellers (
    seller_id VARCHAR(50) PRIMARY KEY,
    seller_zip_code_prefix INT,
    seller_city VARCHAR(100),
    seller_state CHAR(2)
);

/* --------------------------------------------------------------------------
   Table: order_items
   Purpose:
       Store line-item level order detail.
   Notes:
       - One order can contain multiple items.
       - Composite primary key: (order_id, order_item_id)
-------------------------------------------------------------------------- */
CREATE TABLE IF NOT EXISTS order_items (
    order_id VARCHAR(50) NOT NULL,
    order_item_id INT NOT NULL,
    product_id VARCHAR(50) NOT NULL,
    seller_id VARCHAR(50) NOT NULL,
    shipping_limit_date DATETIME,
    price DECIMAL(10,2),
    freight_value DECIMAL(10,2),
    PRIMARY KEY (order_id, order_item_id),
    CONSTRAINT fk_order_items_order
        FOREIGN KEY (order_id) REFERENCES orders(order_id),
    CONSTRAINT fk_order_items_product
        FOREIGN KEY (product_id) REFERENCES products(product_id),
    CONSTRAINT fk_order_items_seller
        FOREIGN KEY (seller_id) REFERENCES sellers(seller_id)
);

/* --------------------------------------------------------------------------
   Table: payments
   Purpose:
       Store order payment details.
   Notes:
       - One order may have multiple payment records.
       - Composite primary key: (order_id, payment_sequential)
-------------------------------------------------------------------------- */
CREATE TABLE IF NOT EXISTS payments (
    order_id VARCHAR(50) NOT NULL,
    payment_sequential INT NOT NULL,
    payment_type VARCHAR(50),
    payment_installments INT,
    payment_value DECIMAL(10,2),
    PRIMARY KEY (order_id, payment_sequential),
    CONSTRAINT fk_payments_order
        FOREIGN KEY (order_id) REFERENCES orders(order_id)
);

/* --------------------------------------------------------------------------
   Table: reviews
   Purpose:
       Store customer review information for orders.
   Notes:
       - review_id is used as the primary key for flexibility.
       - order_id is linked back to the orders table.
       - Review text fields may contain many NULL values.
-------------------------------------------------------------------------- */
CREATE TABLE IF NOT EXISTS reviews (
    review_row_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    review_id VARCHAR(50),
    order_id VARCHAR(50)
        CHARACTER SET utf8mb4
        COLLATE utf8mb4_0900_ai_ci
        NOT NULL,
    review_score INT,
    review_comment_title TEXT
        CHARACTER SET utf8mb4
        COLLATE utf8mb4_unicode_ci,
    review_comment_message TEXT
        CHARACTER SET utf8mb4
        COLLATE utf8mb4_unicode_ci,
    review_creation_date DATETIME,
    review_answer_timestamp DATETIME,
    INDEX idx_reviews_review_id (review_id),
    INDEX idx_reviews_order_id (order_id),
    CONSTRAINT fk_reviews_order
        FOREIGN KEY (order_id) REFERENCES orders(order_id)
);

/* --------------------------------------------------------------------------
   Table: product_category_translation
   Purpose:
       Translate Portuguese product category names into English.
   Notes:
       - Useful for reporting, dashboards, and readable outputs.
-------------------------------------------------------------------------- */
CREATE TABLE IF NOT EXISTS product_category_translation (
    product_category_name VARCHAR(100) PRIMARY KEY,
    product_category_name_english VARCHAR(100)
);