# Olist Delayed Delivery Prediction — Model Results Summary

## 1. Project objective

The goal of this machine learning task is to predict whether a delivered order will arrive late.

### Target definition
- `is_delayed = 1` → the order was delivered **after** the estimated delivery date
- `is_delayed = 0` → the order was delivered **on or before** the estimated delivery date

### Unit of observation
- **One delivered order = one row**

This makes the prediction task a **binary classification problem**.

---

## 2. Dataset overview

The modeling dataset was built from the Olist raw data by combining:
- `orders`
- `order_items`
- `payments`
- `customers`

### Final dataset
- **Rows:** 96,470
- **Columns:** 18
- **Target delay share:** 8.11%

### Why this matters
The dataset is **imbalanced**:
- most orders were delivered on time
- only a smaller share were delayed

Because of this, **accuracy alone is not enough** to evaluate model quality.  
We must pay attention to:
- precision
- recall
- F1-score
- ROC-AUC

---

## 3. Features used

The model used only features that are available without leaking the final delivery outcome.

### Feature groups
- **Purchase timing**
  - purchase year
  - purchase month
  - purchase day of week
  - purchase hour

- **Process timing**
  - approval delay hours
  - carrier delay hours
  - estimated delivery days

- **Order-level aggregated features**
  - item count
  - seller count
  - total price
  - total freight value
  - average item price

- **Payment features**
  - payment count
  - payment total
  - maximum installments

- **Customer geography**
  - customer state

### Leakage avoided
Review variables were **not** used because they are only observed after delivery and would leak future information into the model.

---

## 4. Train/test setup

The dataset was split using a **stratified train/test split**:
- **Train set:** 77,176 rows
- **Test set:** 19,294 rows

Stratification was used to preserve the same delayed vs on-time class balance in both sets.

---

## 5. Model 1 — Logistic Regression (baseline)

Logistic regression was used as the first baseline model because it is:
- simple
- fast
- interpretable
- a standard starting point for binary classification

The model was trained with:
- preprocessing pipeline
- median imputation for numeric variables
- one-hot encoding for categorical variables
- feature scaling for numeric variables
- `class_weight="balanced"` to account for the minority delayed class

### Confusion matrix

| Actual \\ Predicted | On-time (0) | Delayed (1) |
|---|---:|---:|
| **On-time (0)** | 12,520 | 5,209 |
| **Delayed (1)** | 489 | 1,076 |

### Classification metrics

| Metric | Class 0 (On-time) | Class 1 (Delayed) |
|---|---:|---:|
| Precision | 0.9624 | 0.1712 |
| Recall | 0.7062 | 0.6875 |
| F1-score | 0.8146 | 0.2741 |

### Overall metrics
- **Accuracy:** 0.7047
- **ROC-AUC:** 0.7701

### Interpretation
This baseline model captures a large share of delayed orders:
- delayed-order recall is **68.75%**

However, it produces many false alarms:
- delayed-order precision is only **17.12%**

So this model is useful when the business wants to **catch as many risky orders as possible**, even if many alerts turn out to be false positives.

---

## 6. Model 2 — Random Forest

Random forest was used as the second model because it can capture:
- non-linear patterns
- feature interactions
- more complex relationships than logistic regression

The model was trained with:
- preprocessing pipeline
- median imputation for numeric variables
- one-hot encoding for categorical variables
- no scaling for numeric variables
- `class_weight="balanced"`

### Confusion matrix

| Actual \\ Predicted | On-time (0) | Delayed (1) |
|---|---:|---:|
| **On-time (0)** | 16,887 | 842 |
| **Delayed (1)** | 950 | 615 |

### Classification metrics

| Metric | Class 0 (On-time) | Class 1 (Delayed) |
|---|---:|---:|
| Precision | 0.9467 | 0.4221 |
| Recall | 0.9525 | 0.3930 |
| F1-score | 0.9496 | 0.4070 |

### Overall metrics
- **Accuracy:** 0.9071
- **ROC-AUC:** 0.8349

### Interpretation
The random forest model is much more conservative:
- it predicts fewer orders as delayed
- but its delayed predictions are much more reliable

Compared with logistic regression, random forest:
- greatly improves delayed-order precision
- improves delayed-order F1-score
- improves ROC-AUC
- reduces false alarms strongly
- but misses more true delayed orders

So this model is better when the business wants **fewer, more credible delay alerts**.

---

## 7. Model comparison

### Delayed-class comparison

| Metric | Logistic Regression | Random Forest |
|---|---:|---:|
| Precision | 0.1712 | 0.4221 |
| Recall | 0.6875 | 0.3930 |
| F1-score | 0.2741 | 0.4070 |
| ROC-AUC | 0.7701 | 0.8349 |

### Main takeaway
- **Logistic Regression** is better at **catching delayed orders**
- **Random Forest** is better at **reducing false alarms**
- **Random Forest** is the stronger overall model in this project because it has:
  - higher delayed-class precision
  - higher delayed-class F1-score
  - higher ROC-AUC

---

## 8. Business interpretation

This modeling exercise shows that delayed delivery prediction is feasible using:
- order timing data
- aggregated item information
- payment behavior
- customer geography

### Practical interpretation
- If the company wants an **early-warning system** that catches as many risky orders as possible, logistic regression may be useful.
- If the company wants a **more trustworthy alert system** with fewer false alarms, random forest is the better choice.

In a real business setting, the final choice would depend on the operational cost of:
- missing a delayed order
- versus flagging too many orders incorrectly

---

## 9. Limitations and next steps

### Current limitations
- The dataset is imbalanced
- Only a first set of engineered features was used
- Threshold tuning was not yet performed
- More advanced models were not yet tested

### Suggested next steps
- tune the classification threshold
- analyze feature importance
- test gradient boosting / XGBoost
- add visual evaluation charts
- expand the README with ML workflow and findings

---

## 10. Final conclusion

This project successfully built a clean machine learning pipeline for predicting delivery delays.

The workflow included:
- dataset construction from raw relational data
- preprocessing and feature engineering
- logistic regression baseline
- random forest comparison

Among the tested models:
- **Logistic Regression** performed better on delayed-order recall
- **Random Forest** performed better overall and produced more reliable delayed-order predictions