# Olist E-Commerce Analytics & Delivery Delay Prediction

## 1. Project Overview

This project analyzes the Brazilian Olist e-commerce dataset using SQL, Python, and Power BI.

The goal was to build an end-to-end analytics workflow that moves from raw transactional data to:

- structured SQL analysis
- business dashboard reporting
- machine learning prediction of delivery delays

The project combines data engineering, business intelligence, and predictive modeling in one portfolio-ready workflow.

---

## 2. Business Goal

The project was designed to answer three main business questions:

1. **How is the e-commerce business performing over time?**
2. **Which products, sellers, customers, payment behaviors, and delivery patterns matter most?**
3. **Can we predict whether a delivered order will arrive late?**

---

## 3. Tools & Technologies

### SQL
- MySQL
- SQL Workbench

### Python
- Python 3
- pandas
- scikit-learn
- matplotlib
- SQLAlchemy
- PyMySQL

### Business Intelligence
- Power BI Desktop

### Development Environment
- VS Code
- Git / GitHub

---

## 4. Project Workflow

The project followed this workflow:

1. Load raw Olist CSV files into MySQL
2. Clean and validate table structure
3. Build SQL business analysis queries
4. Create reporting views for dashboarding
5. Export summary tables for Power BI
6. Build a multi-page Power BI dashboard
7. Construct a machine learning dataset in Python
8. Train and compare classification models for delayed delivery prediction
9. Interpret model performance and feature importance

---

## 5. Dataset

The project uses the public Olist e-commerce dataset, which includes information on:

- orders
- order items
- payments
- customers
- sellers
- products
- reviews
- product category translations

For the machine learning task, the final modeling dataset was built at the **order level**, with:

- **one delivered order = one row**
- target variable:
  - `is_delayed = 1` if the delivered date was later than the estimated delivery date
  - `is_delayed = 0` otherwise

---

## 6. SQL Analysis

SQL was used to:
- create the database and tables
- validate row counts and data quality
- answer business questions across sales, delivery, seller, payment, and review behavior
- build reporting views for Power BI

### Main SQL analysis areas
- business overview
- monthly order and sales trends
- product category performance
- seller performance
- customer regional analysis
- delivery delay analysis
- payment analysis
- review analysis

### Example SQL outputs
The project produced reusable reporting views such as:
- `vw_monthly_sales_summary`
- `vw_category_sales_summary`
- `vw_delivery_performance_summary`
- `vw_seller_performance_summary`
- `vw_payment_summary`
- `vw_review_summary`
- `vw_customer_regional_summary`

---

## 7. Power BI Dashboard

A 3-page Power BI dashboard was built using exported reporting tables.

### Dashboard pages
- **Executive Overview**
- **Sales, Categories & Sellers**
- **Customers, Payments & Reviews**

### Dashboard screenshots

#### Executive Overview
![Executive Overview](outputs/dashboard_screenshots/executive_overview.png)

#### Sales, Categories & Sellers
![Sales, Categories & Sellers](outputs/dashboard_screenshots/sales_categories_sellers.png)

#### Customers, Payments & Reviews
![Customers, Payments & Reviews](outputs/dashboard_screenshots/customers_payments_reviews.png)

### Dashboard focus areas
- KPI tracking
- sales and customer trends
- product and seller performance
- customer geography
- payment behavior
- review and satisfaction patterns
- delivery performance

---

## 8. Machine Learning

### ML objective
Predict whether a delivered order will be delayed.

### Modeling unit
- one delivered order = one row

### Final dataset
- Rows: 96,470
- Columns: 18
- Delay share: 8.11%

### Feature groups
- purchase timing features
- approval and carrier timing features
- order-level item aggregates
- payment aggregates
- customer state

### Models trained
1. Logistic Regression (baseline)
2. Random Forest

### Model comparison

| Metric | Logistic Regression | Random Forest |
|---|---:|---:|
| Precision (Delayed) | 0.1712 | 0.4221 |
| Recall (Delayed) | 0.6875 | 0.3930 |
| F1-score (Delayed) | 0.2741 | 0.4070 |
| ROC-AUC | 0.7701 | 0.8349 |

### Interpretation
- Logistic Regression was stronger at catching delayed orders.
- Random Forest produced fewer false alarms and achieved better overall delayed-class performance.
- Random Forest was the stronger overall model in this project.

### Feature importance
The most important random forest features included:
- carrier delay hours
- estimated delivery days
- purchase month
- total freight value
- approval delay hours

#### Feature importance chart
![Random Forest Feature Importance](outputs/charts/random_forest_feature_importance_top15.png)

---

## 9. Key Insights

### Business performance
- Orders, customers, and sales increased strongly through 2017 and into 2018.
- Delivered orders were far more common than delayed orders.
- Average delivery days improved after early volatility.

### Product and seller insights
- Health & beauty and watches/gifts were among the strongest categories by sales.
- Bed bath table led by item volume.
- Seller activity was heavily concentrated in São Paulo.

### Customer, payment, and review insights
- São Paulo dominated customer sales and customer volume.
- Credit card was the dominant payment method.
- Most payments were concentrated in lower installment counts.
- On-time deliveries received much stronger review scores than delayed deliveries.

### Machine learning insights
- Delivery delay prediction is feasible using order timing, logistics, payment, and geography features.
- Operational timing variables were the strongest delay signals.
- Carrier handoff timing was the single most important feature in the random forest model.

---

## 10. Project Structure

```text
olist_ecommerce_project/
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── exports/
│
├── notebooks/
├── outputs/
│   ├── charts/
│   ├── dashboard_screenshots/
│   ├── ml/
│   └── reports/
│
├── powerbi/
├── python/
├── sql/
├── README.md
└── requirements.txt
```

---
## 11. How to Run the Project

### SQL
- Create the MySQL database
- Run the table creation scripts
- Load the raw CSV files
- Run the SQL analysis scripts and reporting views

### Power BI
- Use the exported summary CSV files from `data/exports/`
- Open the `.pbix` file in the `powerbi/` folder

### Python / ML
Run the scripts in this order:

1. `python/build_ml_dataset.py`
2. `python/preprocess_ml_data.py`
3. `python/train_logistic_regression.py`
4. `python/train_random_forest.py`
5. `python/feature_importance_random_forest.py`
6. `python/plot_feature_importance.py`

---

## 12. Future Improvements

Possible next steps include:
- threshold tuning for classification models
- additional ML models such as XGBoost
- confusion matrix and ROC visualizations
- richer feature engineering
- direct database-to-dashboard automation
- more advanced Power BI interactivity

---

## 13. Author Notes

This project was built as a portfolio project to demonstrate:
- SQL analytics
- data cleaning and transformation
- dashboard design in Power BI
- machine learning workflow design
- business-oriented interpretation of results

---

## 14. Author

**Berke Pehlivan**  
Econometrics MSc — University of Bonn  
Data Analytics | SQL | Python | Power BI | Econometrics | Statistics