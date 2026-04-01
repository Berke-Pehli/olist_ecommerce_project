# Power BI Dashboard Notes — Olist E-Commerce Project

## Dashboard goal

This dashboard is designed to present the Olist e-commerce business from four angles:

1. overall business performance
2. sales, categories, and sellers
3. delivery and operations
4. customers, payments, and satisfaction

The goal is to make the dashboard portfolio-worthy, business-focused, and easy to explain in interviews or on GitHub.

---

## Recommended dashboard structure

### Page 1 — Executive Overview

#### Purpose
Provide a quick summary of business scale, growth, and service quality.

#### Main business questions
- How large is the business overall?
- Are orders and sales growing over time?
- How well is the business delivering orders?
- What is the overall customer satisfaction level?

#### KPI cards
Place these at the top of the page:
- Total Orders
- Unique Customers
- Total Item Sales
- Total Freight Value
- Average Order Value
- Delivered Order Percentage
- Delayed Order Percentage
- Average Review Score

#### Recommended visuals
1. Monthly Sales Trend  
   - Visual: line chart  
   - X-axis: order_month  
   - Y-axis: total_item_sales

2. Monthly Order Trend  
   - Visual: line chart  
   - X-axis: order_month  
   - Y-axis: total_orders

3. Monthly Unique Customers  
   - Visual: line chart  
   - X-axis: order_month  
   - Y-axis: unique_customers

4. Order Status Breakdown  
   - Visual: bar chart or donut chart  
   - Values: order_count by order_status

#### Notes
This page should be the most polished and easiest to understand. It should work as the “management summary” page.

---

### Page 2 — Sales, Categories, and Sellers

#### Purpose
Show the commercial drivers of the business.

#### Main business questions
- Which categories generate the most revenue?
- Which categories sell the highest number of items?
- Which categories are more premium?
- Which sellers contribute the most to business performance?

#### Recommended visuals
1. Top Categories by Total Sales  
   - Visual: horizontal bar chart  
   - Axis: product_category  
   - Value: total_sales

2. Top Categories by Items Sold  
   - Visual: horizontal bar chart  
   - Axis: product_category  
   - Value: items_sold

3. Top Categories by Average Item Price  
   - Visual: horizontal bar chart  
   - Axis: product_category  
   - Value: average_item_price

4. Top Sellers by Total Sales  
   - Visual: horizontal bar chart  
   - Axis: seller_id  
   - Value: total_sales

5. Top Sellers by Items Sold  
   - Visual: horizontal bar chart  
   - Axis: seller_id  
   - Value: items_sold

6. Seller Distribution by State  
   - Visual: bar chart  
   - Axis: seller_state  
   - Value: seller_count

#### Notes
This page should clearly separate:
- volume leaders
- revenue leaders
- premium-price categories or sellers

That distinction is one of the strongest insights in this project.

---

### Page 3 — Delivery and Operations

#### Purpose
Focus on logistics performance and service reliability.

#### Main business questions
- How often are delivered orders delayed?
- Is delivery performance improving or worsening over time?
- How long does delivery usually take?
- Which areas of the business are more exposed to delay risk?

#### KPI cards
- Delivered Orders
- Delayed Orders
- Delayed Order Percentage
- Average Delivery Days
- Average Delay Days

#### Recommended visuals
1. Monthly Delay Rate  
   - Visual: line chart  
   - X-axis: order_month  
   - Y-axis: delayed_order_pct

2. Monthly Average Delivery Days  
   - Visual: line chart  
   - X-axis: order_month  
   - Y-axis: avg_delivery_days

3. Delay Rate by Seller State  
   - Visual: horizontal bar chart  
   - Axis: seller_state  
   - Value: delayed_order_pct

4. Delay Rate by Product Category  
   - Visual: horizontal bar chart  
   - Axis: product_category  
   - Value: delayed_order_pct

#### Notes
This page is very important because delivery delay is one of the strongest operational findings in the project and later supports the machine learning phase.

---

### Page 4 — Customer, Payments, and Satisfaction

#### Purpose
Show customer geography, payment behavior, and review outcomes.

#### Main business questions
- Where are the strongest customer markets?
- How do customers pay?
- How are reviews distributed?
- How much does delay affect customer satisfaction?

#### Recommended visuals
1. Top Customer Cities by Total Sales  
   - Visual: horizontal bar chart  
   - Axis: customer_city  
   - Value: total_sales

2. Top Customer States by Total Sales  
   - Visual: bar chart or map  
   - Axis/location: customer_state  
   - Value: total_sales

3. Payment Type Distribution  
   - Visual: donut or bar chart  
   - Axis: payment_type  
   - Value: payment_count

4. Installment Distribution  
   - Visual: column chart  
   - Axis: payment_installments  
   - Value: payment_count

5. Review Score Distribution  
   - Visual: column chart  
   - Axis: review_score  
   - Value: review_count

6. Average Review Score: On-Time vs Delayed  
   - Visual: clustered bar chart  
   - Axis: delivery_status  
   - Value: average_review_score

7. Lowest-Rated Product Categories  
   - Visual: horizontal bar chart  
   - Axis: product_category  
   - Value: average_review_score

#### Notes
This page should make one message very clear:

**delayed deliveries are strongly associated with worse review scores.**

That is one of the most important insights in the whole project.

---

## Recommended slicers

Use only a few slicers to keep the dashboard clean.

Recommended slicers:
- Order Month
- Customer State
- Seller State
- Product Category
- Payment Type
- Delivery Status

---

## Recommended data sources for Power BI

The dashboard should be based on reporting-ready SQL outputs or exported CSV files derived from them.

Recommended sources:
- vw_monthly_sales_summary
- vw_category_sales_summary
- vw_delivery_performance_summary
- vw_seller_performance_summary
- vw_payment_summary
- vw_review_summary
- vw_customer_regional_summary

---

## Design principles

- keep the layout clean and professional
- use a limited color palette
- put KPI cards at the top
- use descending sort for ranking visuals
- avoid cluttered pages
- use clear chart titles
- keep labels readable
- format currency consistently
- format percentages to 1 or 2 decimals

---

## Main dashboard story

The dashboard should support this business narrative:

1. Olist shows strong growth in orders and revenue over time.
2. A few categories and sellers drive a large share of business performance.
3. Delivery reliability is generally good, but delays still affect a meaningful share of orders.
4. Delivery delays are strongly linked to lower review scores.
5. Payment behavior is dominated by credit cards and low installment counts.
6. Sales are concentrated in major cities and states.

---

## Final presentation goal

This dashboard should feel like the work of a strong junior data analyst:
- clear business logic
- clean visual structure
- good KPI selection
- strong storytelling
- easy to explain in GitHub and interviews