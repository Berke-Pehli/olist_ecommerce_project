# Model Results Summary

## Final Model Comparison

This summary brings together the main machine learning results from the Olist delayed-delivery prediction project.

### Logistic Regression (default threshold = 0.50)
- Precision (Delayed): 0.1712
- Recall (Delayed): 0.6875
- F1-score (Delayed): 0.2741
- ROC-AUC: 0.7701
- Average Precision: 0.3125

### Random Forest (default threshold = 0.50)
- Precision (Delayed): 0.4221
- Recall (Delayed): 0.3930
- F1-score (Delayed): 0.4070
- ROC-AUC: 0.8349
- Average Precision: 0.3989

### Random Forest (recommended threshold = 0.40)
- Precision (Delayed): 0.3302
- Recall (Delayed): 0.5380
- F1-score (Delayed): 0.4092
- Predicted Delayed Rate: 0.1322
- ROC-AUC: 0.8349
- Average Precision: 0.3989

## Final Interpretation

The project results showed that:

- Logistic Regression served as a useful baseline and achieved stronger delayed-class recall at the default threshold.
- Random Forest produced stronger overall ranking performance, with higher ROC-AUC and Average Precision.
- Threshold tuning showed that Random Forest performed best at a threshold of 0.40 among the tested options.

## Recommended Final Model

The recommended final model for this project is:

**Random Forest with a classification threshold of 0.40**

Why this configuration was recommended:
- it achieved the strongest tested F1-score
- it maintained a better balance between precision and recall
- it provided more practical delayed-order alerts than the default threshold setting
