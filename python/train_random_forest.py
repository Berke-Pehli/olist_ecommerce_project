"""
train_random_forest.py

Purpose:
    Train the Random Forest classifier for delayed-delivery prediction and
    compare its performance against Logistic Regression.

Why this file exists:
    Random Forest is a useful next-step model because it can capture nonlinear
    relationships and interactions more easily than Logistic Regression.

Planned responsibilities:
    - Load the prepared machine learning dataset
    - Train a Random Forest classifier
    - Generate predictions
    - Save performance metrics and feature importance outputs

Target variable:
    is_delayed
        1 = delivered after the estimated delivery date
        0 = delivered on time or earlier
"""