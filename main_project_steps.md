# Olist E-Commerce Project — Main Project Steps

## Phase 1 — Business Understanding and Project Scope

### Project Title
Olist E-Commerce Analytics and Delivery Delay Prediction

### Business Problem
The company needs better visibility into sales performance, seller performance, and delivery reliability. It also wants to identify patterns behind late deliveries to improve operations and customer experience.

### Analytics Goal
Build an end-to-end analytics workflow using MySQL, Python, and Power BI to analyze transactional e-commerce data and prepare reporting outputs.

### Machine Learning Goal
Predict whether an order will be delivered late using classification models.

### Classification Target
`is_delayed`
- 1 = delivered after estimated delivery date
- 0 = delivered on time or earlier

### Planned Models
- Logistic Regression
- Random Forest
- Optional PCA extension

### Main Business Questions
- How do orders and revenue change over time?
- Which product categories and sellers perform best?
- What share of orders are delivered late?
- Which factors are associated with delivery delays?
- Can delayed deliveries be predicted?

### Project Scope
Included:
- MySQL schema design
- SQL analysis
- Python data preparation
- Power BI dashboard
- ML extension

Not included in Version 1:
- deployment
- cloud pipeline
- real-time system
- advanced production orchestration

---

## Phase 2 — Dataset Understanding and Relationship Mapping

### Main Dataset
Brazilian E-Commerce Public Dataset by Olist

### Core Tables Chosen for Version 1
- orders
- order_items
- products
- customers
- sellers
- payments
- reviews

### Deferred Table
- geolocation

### Additional Useful Support Table
- product_category_name_translation

### Why These Tables
These tables support the main project goals:
- sales analysis
- seller analysis
- delivery analysis
- customer insights
- review analysis
- delayed delivery prediction

### Main Relationships
- customers 1-to-many orders
- orders 1-to-many order_items
- products 1-to-many order_items
- sellers 1-to-many order_items
- orders 1-to-many payments
- orders 0/1-to-1 reviews (to be validated later)

### Notes
The `orders` table is the central operational table because it contains status and delivery timestamps needed for delay analysis and target creation.