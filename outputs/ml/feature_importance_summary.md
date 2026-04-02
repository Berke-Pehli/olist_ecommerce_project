# Random Forest Feature Importance Summary

## Objective
This analysis examines which features were most important in the random forest model used to predict whether a delivered Olist order would be delayed.

### Prediction target
- `is_delayed = 1` → delivered after the estimated delivery date
- `is_delayed = 0` → delivered on time or early

### Why this matters
Model performance tells us **how well** the model predicts delays.  
Feature importance helps explain **why** the model makes those predictions and which business factors appear to matter most.

---

## Top feature importance results

| Rank | Feature | Importance |
|---|---|---:|
| 1 | carrier_delay_hours | 0.169218 |
| 2 | estimated_delivery_days | 0.147833 |
| 3 | purchase_month | 0.122791 |
| 4 | total_freight_value | 0.077841 |
| 5 | approval_delay_hours | 0.075770 |
| 6 | payment_total | 0.061063 |
| 7 | avg_item_price | 0.057602 |
| 8 | total_price | 0.057111 |
| 9 | purchase_hour | 0.046027 |
| 10 | purchase_dayofweek | 0.031376 |
| 11 | max_installments | 0.027425 |
| 12 | customer_state_SP | 0.026209 |
| 13 | purchase_year | 0.020607 |
| 14 | customer_state_RJ | 0.014459 |
| 15 | customer_state_MG | 0.011690 |

## Interpretation

### 1. Carrier handoff timing is the strongest risk signal
The most important feature was `carrier_delay_hours`, which measures how long it takes between order approval and delivery to the carrier.

This suggests that delay risk is strongly connected to early operational execution, especially the handoff from seller or warehouse processes to the shipping network.

### 2. Promised delivery window matters
`estimated_delivery_days` was the second most important feature.

This indicates that the original promised time window contains meaningful information about delivery risk. Longer or more complex delivery windows may reflect harder-to-fulfill orders.

### 3. Seasonality is important
`purchase_month` ranked very highly, showing that delay risk changes across the calendar year.

This suggests that seasonal demand, holiday pressure, or peak logistics periods likely affect fulfillment performance.

### 4. Order value and freight-related features matter
Important features such as:
- `total_freight_value`
- `payment_total`
- `avg_item_price`
- `total_price`

suggest that more expensive or logistically heavier orders may have different delay risk profiles.

### 5. Approval timing also contributes
`approval_delay_hours` shows that delay risk is influenced not only by shipping, but also by earlier internal process delays.

### 6. Geography matters, but less than process timing
Customer state variables such as `customer_state_SP`, `customer_state_RJ`, and `customer_state_MG` appeared in the top features, but their importance was lower than the main timing variables.

This suggests that geography plays a role, but operational timing variables are more important for predicting delays.

## Business takeaway
The random forest model suggests that delivery delay risk is driven primarily by:
- operational timing
- delivery promise structure
- seasonality
- order logistics complexity

This means that a business seeking to reduce delays should pay close attention to:
- approval and carrier handoff timing
- peak-season operational planning
- higher-cost and higher-freight orders
- region-specific delivery processes where relevant

---

## 5. Key takeaway

The model suggests that delivery delay is not random.

Instead, delay risk appears to be closely associated with:
- order processing speed
- carrier handoff timing
- shipping complexity
- seasonal operational pressure

This makes delayed-delivery prediction a meaningful and business-relevant machine learning task.