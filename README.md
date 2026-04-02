# Olist E-Commerce Analytics & Delivery Delay Prediction

## 1. Project Overview

This project analyzes the Brazilian Olist e-commerce dataset using **MySQL, Python, and Power BI**.

The goal was to build an end-to-end analytics workflow that moves from raw transactional data to:

- structured SQL analysis
- business dashboard reporting
- machine learning prediction of delivery delays

The project combines data preparation, business intelligence, and predictive modeling in one portfolio-ready workflow. It was designed to reflect a realistic analytics process: storing and querying relational data in MySQL, transforming and modeling data in Python, and presenting business insights in Power BI. The current README builds on your existing project documentation and results. :contentReference[oaicite:0]{index=0}

---

## 2. Business Goal

This project was designed to answer three main business questions:

1. **How is the e-commerce business performing over time?**
2. **Which products, sellers, customers, payment behaviors, and delivery patterns matter most?**
3. **Can we predict whether a delivered order will arrive late?**

---

## 3. Tools & Technologies

### SQL
- MySQL
- MySQL Workbench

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
- Git
- GitHub

---
## 4. Project Structure

```text
olist_ecommerce_project/
│
├── data/
│   ├── exports/
│   │   ├── category_sales_summary.csv
│   │   ├── customer_regional_summary.csv
│   │   ├── delivery_performance_summary.csv
│   │   ├── monthly_sales_summary.csv
│   │   ├── payment_summary.csv
│   │   ├── review_summary.csv
│   │   └── seller_performance_summary.csv
│   │
│   ├── processed/
│   │   └── ml_order_delay_dataset.csv
│   │
│   └── raw/
│       ├── .gitkeep
│       ├── olist_customers_dataset.csv
│       ├── olist_geolocation_dataset.csv
│       ├── olist_order_items_dataset.csv
│       ├── olist_order_payments_dataset.csv
│       ├── olist_order_reviews_dataset.csv
│       ├── olist_orders_dataset.csv
│       ├── olist_products_dataset.csv
│       ├── olist_sellers_dataset.csv
│       └── product_category_name_translation.csv
│
├── outputs/
│   ├── charts/
│   │   ├── confusion_matrix_logistic_regression.png
│   │   ├── confusion_matrix_random_forest.png
│   │   ├── precision_recall_curve_comparison.png
│   │   ├── random_forest_feature_importance_top15.png
│   │   └── roc_curve_comparison.png
│   │
│   ├── dashboard_screenshots/
│   │   ├── customers_payments_reviews.png
│   │   ├── executive_overview.png
│   │   └── sales_categories_sellers.png
│   │
│   ├── ml/
│   │   ├── feature_importance_summary.md
│   │   └── model_results_summary.md
│   │
│   └── tables/
│       ├── model_comparison_summary.csv
│       └── threshold_tuning_results.csv
│
├── powerbi/
│   ├── dashboard_insights.md
│   ├── dashboard_notes.md
│   ├── export_tables_guide.md
│   ├── measures_kpis.md
│   └── olist_ecommerce_dashboard.pbix
│
├── python/
│   ├── build_ml_dataset.py
│   ├── compare_models.py
│   ├── export_for_powerbi.py
│   ├── feature_importance_random_forest.py
│   ├── load_to_mysql.py
│   ├── plot_confusion_matrices.py
│   ├── plot_feature_importance.py
│   ├── plot_precision_recall_curves.py
│   ├── plot_roc_curves.py
│   ├── preprocess_ml_data.py
│   ├── threshold_tuning.py
│   ├── train_logistic_regression.py
│   └── train_random_forest.py
│
├── sql/
│   ├── 01_create_database.sql
│   ├── 02_create_tables.sql
│   ├── 03_load_or_import_notes.sql
│   ├── 04_data_checks.sql
│   ├── 05_analysis_queries.sql
│   └── 06_reporting_views.sql
│
├── .env
├── .env.example
├── .gitignore
├── main_project_steps.md
├── README.md
└── requirements.txt
```
---
## 5. Project Workflow

The project followed this workflow:

1. Loaded raw Olist CSV files into MySQL
2. Cleaned and validated table structure
3. Built SQL business analysis queries
4. Created reporting views for dashboarding
5. Exported summary tables for Power BI
6. Built a multi-page Power BI dashboard
7. Constructed a machine learning dataset in Python
8. Trained and compared classification models for delayed delivery prediction
9. Interpreted model performance, feature importance, and threshold tradeoffs

---

## 6. Database Schema

The following diagram shows the main relational structure used in the SQL analysis and machine learning workflow. The core relationships connect customers to orders, orders to payments and reviews, and order items to products and sellers.

![Olist Database Schema](outputs/charts/olist_schema_diagram.png)

---

## 7. Dataset

This project uses the public **Olist Brazilian E-Commerce Dataset**, which includes information on:

- orders
- order items
- payments
- customers
- sellers
- products
- reviews
- product category translations

For the machine learning task, the final modeling dataset was built at the **order level**, where:

- **one delivered order = one row**
- the target variable is:
  - `is_delayed = 1` if the delivered date was later than the estimated delivery date
  - `is_delayed = 0` otherwise

### Final ML dataset
- **Rows:** 96,470
- **Columns:** 18
- **Delayed order share:** 8.11%

Because delayed orders represent a relatively small share of the dataset, this became an **imbalanced classification problem**, which made threshold tuning and Precision-Recall analysis especially important.

---

## 8. SQL Analysis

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

## 9. Power BI Dashboard

A **3-page Power BI dashboard** was built using exported reporting tables.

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

## 10. Machine Learning

### Objective
Predict whether a delivered order will be delayed.

### Modeling unit
- one delivered order = one row

### Feature groups
- purchase timing features
- approval and carrier timing features
- order-level item aggregates
- payment aggregates
- customer state

### Models trained
1. **Logistic Regression** (baseline)
2. **Random Forest**

### Baseline model comparison

| Metric | Logistic Regression | Random Forest |
|---|---:|---:|
| Precision (Delayed) | 0.1712 | 0.4221 |
| Recall (Delayed) | 0.6875 | 0.3930 |
| F1-score (Delayed) | 0.2741 | 0.4070 |
| ROC-AUC | 0.7701 | 0.8349 |

### Interpretation

- **Logistic Regression** captured more delayed orders and therefore achieved stronger recall for the delayed class.
- **Random Forest** produced fewer false alarms and achieved stronger delayed-class precision and F1-score.
- Based on the balance of precision, F1-score, ROC-AUC, and Average Precision, **Random Forest was the stronger overall model** in this project.

---

## 11. Advanced Model Evaluation

To evaluate the models more realistically, the project went beyond the default classification report and included:

- confusion matrices
- ROC curve comparison
- Precision-Recall curve comparison
- threshold tuning
- final model comparison summary

### Confusion matrix interpretation

The confusion matrices showed a clear tradeoff between the two models:

- **Logistic Regression** identified more delayed orders, but it also generated many false positives.
- **Random Forest** produced far fewer false positives, making its delay predictions more selective and operationally reliable.

This means the two models support different business priorities:

- **Logistic Regression** is more useful when the goal is to catch as many delayed orders as possible.
- **Random Forest** is more useful when the goal is to generate fewer but more credible delay alerts.

#### Confusion Matrix — Logistic Regression
![Confusion Matrix - Logistic Regression](outputs/charts/confusion_matrix_logistic_regression.png)

#### Confusion Matrix — Random Forest
![Confusion Matrix - Random Forest](outputs/charts/confusion_matrix_random_forest.png)

---

### ROC curve interpretation

The ROC curve comparison showed that both models performed clearly better than a random classifier, but **Random Forest achieved stronger overall discrimination**.

- **Logistic Regression ROC-AUC:** 0.7701
- **Random Forest ROC-AUC:** 0.8349

This suggests that Random Forest is the stronger ranking model across many possible classification thresholds.

![ROC Curve Comparison](outputs/charts/roc_curve_comparison.png)

---

### Precision-Recall interpretation

Because delayed orders represent only a small share of the dataset, Precision-Recall analysis was especially important.

- **Logistic Regression Average Precision:** 0.3125
- **Random Forest Average Precision:** 0.3989
- **Baseline delayed-order rate:** 0.0811

The Precision-Recall curve showed that **Random Forest maintained higher precision than Logistic Regression across most recall levels**, making it the stronger practical model for this imbalanced classification problem.

![Precision-Recall Curve Comparison](outputs/charts/precision_recall_curve_comparison.png)

---

## 12. Threshold Tuning

The default classification threshold of `0.50` was not automatically the best business choice, so threshold tuning was performed for both models.

### Threshold tuning summary

| Model | Threshold | Precision (Delayed) | Recall (Delayed) | F1-score (Delayed) | Predicted Delayed Rate |
|---|---:|---:|---:|---:|---:|
| Logistic Regression | 0.20 | 0.0956 | 0.9764 | 0.1741 | 0.8287 |
| Logistic Regression | 0.30 | 0.1135 | 0.9131 | 0.2020 | 0.6524 |
| Logistic Regression | 0.40 | 0.1380 | 0.8173 | 0.2362 | 0.4803 |
| Logistic Regression | 0.50 | 0.1712 | 0.6875 | 0.2741 | 0.3257 |
| Logistic Regression | 0.60 | 0.2176 | 0.5304 | 0.3086 | 0.1977 |
| Random Forest | 0.20 | 0.1818 | 0.8281 | 0.2982 | 0.3694 |
| Random Forest | 0.30 | 0.2559 | 0.6952 | 0.3741 | 0.2203 |
| Random Forest | 0.40 | 0.3302 | 0.5380 | 0.4092 | 0.1322 |
| Random Forest | 0.50 | 0.4221 | 0.3930 | 0.4070 | 0.0755 |
| Random Forest | 0.60 | 0.5321 | 0.2543 | 0.3441 | 0.0388 |

### Threshold tuning interpretation

- For **Logistic Regression**, the strongest tested F1-score appeared at **0.60**.
- For **Random Forest**, the strongest tested F1-score appeared at **0.40**.
- This showed that the default threshold of `0.50` was slightly too strict for Random Forest in this problem.

### Recommended final model

Based on the full evaluation process, the recommended final model is:

**Random Forest with a classification threshold of 0.40**

Why this configuration was recommended:

- it achieved the strongest tested F1-score
- it maintained a better balance between precision and recall
- it produced more practical delayed-order alerts than the default threshold setting

---

## 13. Feature Importance

To improve interpretability, Random Forest feature importance was extracted after training.

### Most important features
- carrier delay hours
- estimated delivery days
- purchase month
- total freight value
- approval delay hours

### Interpretation

The most important features suggest that **operational timing variables** were the strongest signals of delay risk. This makes business sense: handoff timing, approval timing, and delivery window expectations all contribute directly to whether an order arrives late.

#### Feature importance chart
![Random Forest Feature Importance](outputs/charts/random_forest_feature_importance_top15.png)

---

## 14. Key Insights

### Business performance
- Orders, customers, and sales increased strongly throughout 2017 and into 2018.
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
- On-time deliveries received substantially stronger review scores than delayed deliveries.

### Machine learning insights
- Delivery delay prediction is feasible using order timing, logistics, payment, and geography features.
- Operational timing variables were the strongest delay signals.
- Random Forest was the strongest overall model.
- A threshold of **0.40** improved the practical balance between catching delayed orders and avoiding too many false alarms.

---

## 15. How to Run the Project

### SQL
- Create the MySQL database
- Run the table creation scripts
- Load the raw CSV files
- Run the SQL analysis scripts and reporting view scripts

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
7. `python/plot_confusion_matrices.py`
8. `python/plot_roc_curves.py`
9. `python/plot_precision_recall_curves.py`
10. `python/threshold_tuning.py`
11. `python/compare_models.py`

---

## 16. Skills Demonstrated

This project demonstrates skills in:

- SQL analytics and relational querying
- data cleaning and validation
- dashboard design in Power BI
- Python-based machine learning workflows
- classification model evaluation
- threshold tuning for imbalanced classification
- feature importance interpretation
- business-oriented communication of analytical results

---

## 17. Future Improvements

Possible next steps include:

- hyperparameter tuning for Random Forest
- testing additional models such as XGBoost
- richer feature engineering
- calibration of predicted probabilities
- direct database-to-dashboard automation
- more advanced Power BI interactivity

---

## 18. Author

**Berke Pehlivan**  
Econometrics MSc — University of Bonn  
Data Analytics | SQL | Python | Power BI | Econometrics | Statistics