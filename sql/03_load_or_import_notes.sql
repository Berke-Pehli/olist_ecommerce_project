/*
Purpose:
    Document the data-loading plan for the Olist e-commerce project.

Why this file exists:
    The initial dataset loading may be performed using MySQL import tools
    rather than one fully automated SQL-only script. This file records the
    correct table loading order and the matching CSV source files.

Important loading order:
    1. customers
    2. products
    3. sellers
    4. product_category_translation
    5. orders
    6. order_items
    7. payments
    8. reviews

CSV-to-table mapping:
    olist_customers_dataset.csv                -> customers
    olist_products_dataset.csv                 -> products
    olist_sellers_dataset.csv                  -> sellers
    product_category_name_translation.csv      -> product_category_translation
    olist_orders_dataset.csv                   -> orders
    olist_order_items_dataset.csv              -> order_items
    olist_order_payments_dataset.csv           -> payments
    olist_order_reviews_dataset.csv            -> reviews

Notes:
    - Geolocation is intentionally postponed in Version 1.
    - Parent tables must be loaded before child tables because foreign keys are active.
    - After each import, validation checks should be run.
*/