"""
train_logistic_regression.py

Purpose:
    Train the baseline Logistic Regression model for predicting whether an order
    will be delivered late.

Why this file exists:
    Logistic Regression is the first classification model in this project. It is
    interpretable, beginner-friendly, and useful as a baseline before comparing
    it with a more flexible model such as Random Forest.

Planned responsibilities:
    - Load the prepared machine learning dataset
    - Train a Logistic Regression classifier
    - Generate predictions and probabilities
    - Save evaluation outputs for later comparison

Target variable:
    is_delayed
        1 = delivered after the estimated delivery date
        0 = delivered on time or earlier
"""