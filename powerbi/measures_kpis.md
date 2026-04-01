# Power BI Measures and KPI Notes — Olist E-Commerce Project

## Purpose

This file documents the main KPIs and measures planned for the Power BI dashboard.

The goal is to:
- keep business definitions consistent
- make dashboard logic easy to explain
- support future DAX implementation in Power BI
- make the project more professional and portfolio-ready

---

## KPI 1 — Total Orders

### Definition
Total number of distinct orders in the dataset.

### Business meaning
Shows the total demand processed by the business.

### Example logic
- SQL: `COUNT(DISTINCT order_id)`

### Dashboard use
- Executive Overview
- trend analysis
- regional summaries

---

## KPI 2 — Unique Customers

### Definition
Total number of distinct customers based on `customer_unique_id`.

### Business meaning
Measures the size of the customer base.

### Why `customer_unique_id` matters
The dataset assigns a different `customer_id` to each order instance, but `customer_unique_id` identifies the actual repeat customer.

### Example logic
- SQL: `COUNT(DISTINCT customer_unique_id)`

### Dashboard use
- Executive Overview
- customer analysis
- growth tracking

---

## KPI 3 — Total Item Sales

### Definition
Sum of item prices from `order_items`.

### Business meaning
Measures product revenue before freight.

### Example logic
- SQL: `SUM(price)`

### Dashboard use
- Executive Overview
- category analysis
- seller analysis
- regional analysis

---

## KPI 4 — Total Freight Value

### Definition
Sum of freight charges from `order_items`.

### Business meaning
Measures the logistics-related monetary component charged on orders.

### Example logic
- SQL: `SUM(freight_value)`

### Dashboard use
- Executive Overview
- delivery and operations page
- regional summaries

---

## KPI 5 — Average Order Value

### Definition
Total item sales divided by total distinct orders.

### Business meaning
Shows how much value the average order generates.

### Example logic
- SQL: `SUM(price) / COUNT(DISTINCT order_id)`

### Dashboard use
- Executive Overview
- monthly trend analysis
- regional analysis

---

## KPI 6 — Delivered Orders

### Definition
Number of orders with `order_status = 'delivered'`.

### Business meaning
Measures how many orders were successfully completed and delivered.

### Example logic
- SQL filter: `WHERE order_status = 'delivered'`

### Dashboard use
- Executive Overview
- Delivery and Operations page

---

## KPI 7 — Delivered Order Percentage

### Definition
Delivered orders divided by total orders.

### Business meaning
Shows the share of all orders that reached successful completion.

### Example logic
- delivered orders / total orders

### Dashboard use
- Executive Overview

---

## KPI 8 — Delayed Orders

### Definition
Delivered orders where:
`order_delivered_customer_date > order_estimated_delivery_date`

### Business meaning
Counts orders that arrived later than promised.

### Example logic
- SQL case expression based on actual vs estimated delivery date

### Dashboard use
- Delivery and Operations page

---

## KPI 9 — Delayed Order Percentage

### Definition
Delayed delivered orders divided by delivered orders.

### Business meaning
Shows operational reliability and the frequency of late delivery.

### Example logic
- delayed delivered orders / delivered orders

### Dashboard use
- Executive Overview
- Delivery and Operations page

### Important note
This KPI should be calculated only on delivered orders with both actual and estimated delivery dates available.

---

## KPI 10 — Average Delivery Days

### Definition
Average number of days between `order_purchase_timestamp` and `order_delivered_customer_date`.

### Business meaning
Measures how long customers wait to receive orders.

### Example logic
- SQL: `AVG(TIMESTAMPDIFF(DAY, order_purchase_timestamp, order_delivered_customer_date))`

### Dashboard use
- Delivery and Operations page

---

## KPI 11 — Average Delay Days

### Definition
Average number of late days for delayed delivered orders only.

### Business meaning
Shows how severe delays are when they happen.

### Example logic
- SQL: `AVG(TIMESTAMPDIFF(DAY, order_estimated_delivery_date, order_delivered_customer_date))`
- only for delayed delivered orders

### Dashboard use
- Delivery and Operations page

---

## KPI 12 — Average Review Score

### Definition
Average review score from the `reviews` table.

### Business meaning
Measures overall customer satisfaction.

### Example logic
- SQL: `AVG(review_score)`

### Dashboard use
- Executive Overview
- Customer, Payments, and Satisfaction page

---

## KPI 13 — Review Score Distribution

### Definition
Count of reviews for each score from 1 to 5.

### Business meaning
Shows satisfaction distribution instead of only the average.

### Example logic
- SQL group by `review_score`

### Dashboard use
- Customer, Payments, and Satisfaction page

---

## KPI 14 — Average Review Score for Delayed vs On-Time Orders

### Definition
Average review score split by:
- delayed
- on_time

### Business meaning
Shows the relationship between delivery performance and satisfaction.

### Example logic
Case expression:
- delayed if actual delivery date > estimated delivery date
- on_time otherwise

### Dashboard use
- Customer, Payments, and Satisfaction page

### Important insight
This is one of the strongest analytical findings in the whole project.

---

## KPI 15 — Items Sold

### Definition
Count of rows in `order_items`, or aggregated count within category/seller views.

### Business meaning
Shows sales volume rather than monetary value.

### Example logic
- SQL: `COUNT(*)`

### Dashboard use
- category analysis
- seller analysis

---

## KPI 16 — Total Sales by Category

### Definition
Sum of item prices grouped by product category.

### Business meaning
Shows which categories drive the most revenue.

### Dashboard use
- Sales, Categories, and Sellers page

---

## KPI 17 — Average Item Price by Category

### Definition
Average item price grouped by category.

### Business meaning
Helps distinguish premium categories from volume-driven categories.

### Dashboard use
- Sales, Categories, and Sellers page

---

## KPI 18 — Total Sales by Seller

### Definition
Sum of item prices grouped by seller.

### Business meaning
Identifies the highest-revenue sellers.

### Dashboard use
- Sales, Categories, and Sellers page

---

## KPI 19 — Seller Count by State

### Definition
Count of sellers grouped by seller state.

### Business meaning
Shows supply-side geographic concentration.

### Dashboard use
- Sales, Categories, and Sellers page
- Delivery and Operations page

---

## KPI 20 — Payment Type Distribution

### Definition
Count of payment records grouped by payment type.

### Business meaning
Shows how customers most commonly pay.

### Dashboard use
- Customer, Payments, and Satisfaction page

---

## KPI 21 — Total Payment Value by Payment Type

### Definition
Sum of payment value grouped by payment type.

### Business meaning
Shows the monetary importance of each payment method.

### Dashboard use
- Customer, Payments, and Satisfaction page

---

## KPI 22 — Installment Distribution

### Definition
Count of payments grouped by installment count.

### Business meaning
Shows customer financing behavior.

### Dashboard use
- Customer, Payments, and Satisfaction page

---

## KPI 23 — Customer Regional Sales

### Definition
Sales aggregated by customer state and city.

### Business meaning
Shows where demand is strongest geographically.

### Dashboard use
- Customer, Payments, and Satisfaction page
- map or regional ranking visuals

---

## Recommended DAX implementation approach later

When building Power BI on Windows:
- use measures for core KPIs
- use dimension fields for slicers
- use reporting summary tables or exported CSVs for stable dashboard logic

For your current level, using prepared summary tables is the best option.

---

## Main business story supported by these KPIs

The KPI set should support the following narrative:

1. Olist is growing in orders and revenue.
2. Revenue is concentrated in key categories and sellers.
3. Delivery reliability matters operationally.
4. Delays strongly reduce customer satisfaction.
5. Payment behavior is dominated by credit cards.
6. Demand is geographically concentrated in major cities and states.

---

## Portfolio note

These KPIs should not be treated as random numbers.  
Each KPI should help answer a real business question and support a clear dashboard story.