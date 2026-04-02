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

Input file:
    - data/processed/ml_order_delay_dataset.csv
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


# ---------------------------------------------------------------------
# Project paths
# ---------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ML_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "ml_order_delay_dataset.csv"


# ---------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------

def load_ml_dataset() -> pd.DataFrame:
    """
    Load the processed ML dataset.

    Returns:
        ML dataframe.
    """
    print("Loading ML dataset...")
    df = pd.read_csv(ML_DATA_PATH)
    print(f"Dataset shape: {df.shape}")
    print("-" * 60)
    return df


# ---------------------------------------------------------------------
# Feature preparation
# ---------------------------------------------------------------------

def split_features_and_target(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """
    Split dataframe into feature matrix X and target vector y.

    Args:
        df: ML dataframe.

    Returns:
        X, y
    """
    X = df.drop(columns=["order_id", "is_delayed"])
    y = df["is_delayed"]

    print(f"X shape: {X.shape}")
    print(f"y shape: {y.shape}")
    print("-" * 60)

    return X, y


def identify_column_types() -> tuple[list[str], list[str]]:
    """
    Define numeric and categorical feature lists.

    Returns:
        numeric_features, categorical_features
    """
    numeric_features = [
        "purchase_year",
        "purchase_month",
        "purchase_dayofweek",
        "purchase_hour",
        "approval_delay_hours",
        "carrier_delay_hours",
        "estimated_delivery_days",
        "item_count",
        "seller_count",
        "total_price",
        "total_freight_value",
        "avg_item_price",
        "payment_count",
        "payment_total",
        "max_installments",
    ]

    categorical_features = [
        "customer_state",
    ]

    return numeric_features, categorical_features


def create_train_test_split(
    X: pd.DataFrame,
    y: pd.Series,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    """
    Create a stratified train/test split.

    Args:
        X: Features
        y: Target

    Returns:
        X_train, X_test, y_train, y_test
    """
    print("Creating stratified train/test split...")

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y,
    )

    print(f"X_train shape: {X_train.shape}")
    print(f"X_test shape: {X_test.shape}")
    print(f"y_train shape: {y_train.shape}")
    print(f"y_test shape: {y_test.shape}")
    print("-" * 60)

    return X_train, X_test, y_train, y_test


# ---------------------------------------------------------------------
# Pipeline creation
# ---------------------------------------------------------------------

def build_model_pipeline(
    numeric_features: list[str],
    categorical_features: list[str],
) -> Pipeline:
    """
    Build the full modeling pipeline:
    - numeric imputation
    - categorical imputation + one-hot encoding
    - random forest classifier

    Notes:
        - Random forest does not require feature scaling.
        - We use class_weight='balanced' because the delayed class is smaller.

    Args:
        numeric_features: Numeric columns
        categorical_features: Categorical columns

    Returns:
        Full sklearn pipeline
    """
    print("Building random forest pipeline...")

    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
        ]
    )

    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numeric_pipeline, numeric_features),
            ("cat", categorical_pipeline, categorical_features),
        ]
    )

    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=None,
        min_samples_split=10,
        min_samples_leaf=5,
        random_state=42,
        n_jobs=-1,
        class_weight="balanced",
    )

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", model),
        ]
    )

    print("Pipeline created successfully.")
    print("-" * 60)

    return pipeline


# ---------------------------------------------------------------------
# Training and evaluation
# ---------------------------------------------------------------------

def train_model(
    pipeline: Pipeline,
    X_train: pd.DataFrame,
    y_train: pd.Series,
) -> Pipeline:
    """
    Fit the random forest pipeline.

    Args:
        pipeline: Full modeling pipeline
        X_train: Training features
        y_train: Training target

    Returns:
        Fitted pipeline
    """
    print("Training random forest model...")
    pipeline.fit(X_train, y_train)
    print("Training completed.")
    print("-" * 60)

    return pipeline


def evaluate_model(
    pipeline: Pipeline,
    X_test: pd.DataFrame,
    y_test: pd.Series,
) -> None:
    """
    Evaluate the trained model on the test set.

    Metrics reported:
    - confusion matrix
    - classification report
    - ROC-AUC

    Args:
        pipeline: Trained pipeline
        X_test: Test features
        y_test: Test target
    """
    print("Evaluating model...")

    y_pred = pipeline.predict(X_test)
    y_pred_proba = pipeline.predict_proba(X_test)[:, 1]

    print("Confusion Matrix:")
    print(confusion_matrix(y_test, y_pred))
    print("-" * 60)

    print("Classification Report:")
    print(classification_report(y_test, y_pred, digits=4))
    print("-" * 60)

    roc_auc = roc_auc_score(y_test, y_pred_proba)
    print(f"ROC-AUC: {roc_auc:.4f}")
    print("-" * 60)


def main() -> None:
    """
    Run the random forest workflow.
    """
    df = load_ml_dataset()
    X, y = split_features_and_target(df)

    numeric_features, categorical_features = identify_column_types()

    X_train, X_test, y_train, y_test = create_train_test_split(X, y)

    pipeline = build_model_pipeline(
        numeric_features=numeric_features,
        categorical_features=categorical_features,
    )

    pipeline = train_model(
        pipeline=pipeline,
        X_train=X_train,
        y_train=y_train,
    )

    evaluate_model(
        pipeline=pipeline,
        X_test=X_test,
        y_test=y_test,
    )

    print("Random forest workflow completed successfully.")


if __name__ == "__main__":
    main()