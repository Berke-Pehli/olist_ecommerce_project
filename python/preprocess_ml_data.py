"""
preprocess_ml_data.py

Purpose:
    Load the machine learning dataset for delayed-order prediction,
    inspect it, split it into train/test sets, and build a clean
    preprocessing pipeline for numeric and categorical features.

Why this file exists:
    After building the order-level ML dataset, we need a reusable step that:
    - separates features and target
    - identifies numeric and categorical columns
    - imputes missing values
    - scales numeric features where useful
    - one-hot encodes categorical variables
    - creates train/test sets safely using stratification

Input file:
    - data/processed/ml_order_delay_dataset.csv

This file does not train a model yet.
It prepares the data so later model scripts can use it cleanly.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


# ---------------------------------------------------------------------
# Project paths
# ---------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"
ML_DATA_PATH = PROCESSED_DATA_DIR / "ml_order_delay_dataset.csv"


# ---------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------

def load_ml_dataset() -> pd.DataFrame:
    """
    Load the processed ML dataset from disk.

    Returns:
        ML dataframe.
    """
    print("Loading ML dataset...")
    df = pd.read_csv(ML_DATA_PATH)

    print(f"Dataset shape: {df.shape}")
    print("Columns:")
    print(list(df.columns))
    print("-" * 60)

    return df


# ---------------------------------------------------------------------
# Feature / target setup
# ---------------------------------------------------------------------

def split_features_and_target(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """
    Split dataframe into predictors X and target y.

    We exclude:
    - order_id (identifier only)
    - is_delayed (target)

    Args:
        df: ML dataframe.

    Returns:
        X, y
    """
    print("Splitting features and target...")

    X = df.drop(columns=["order_id", "is_delayed"])
    y = df["is_delayed"]

    print(f"X shape: {X.shape}")
    print(f"y shape: {y.shape}")
    print("-" * 60)

    return X, y


def identify_column_types(X: pd.DataFrame) -> tuple[list[str], list[str]]:
    """
    Identify numeric and categorical columns.

    Args:
        X: Feature dataframe.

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

    print("Numeric features:")
    print(numeric_features)
    print()

    print("Categorical features:")
    print(categorical_features)
    print("-" * 60)

    return numeric_features, categorical_features


# ---------------------------------------------------------------------
# Train/test split
# ---------------------------------------------------------------------

def create_train_test_split(
    X: pd.DataFrame,
    y: pd.Series,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    """
    Create a stratified train/test split.

    Why stratify:
        The target is imbalanced, so we want train and test sets to preserve
        roughly the same delayed vs on-time proportions.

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

    print("Target share in y_train:")
    print((y_train.value_counts(normalize=True) * 100).round(2))
    print()

    print("Target share in y_test:")
    print((y_test.value_counts(normalize=True) * 100).round(2))
    print("-" * 60)

    return X_train, X_test, y_train, y_test


# ---------------------------------------------------------------------
# Preprocessing pipelines
# ---------------------------------------------------------------------

def build_preprocessor(
    numeric_features: list[str],
    categorical_features: list[str],
) -> ColumnTransformer:
    """
    Build the preprocessing pipeline for numeric and categorical data.

    Numeric pipeline:
    - median imputation
    - standard scaling

    Categorical pipeline:
    - most frequent imputation
    - one-hot encoding

    Args:
        numeric_features: List of numeric columns
        categorical_features: List of categorical columns

    Returns:
        A fitted-ready ColumnTransformer
    """
    print("Building preprocessing pipelines...")

    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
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

    print("Preprocessor created successfully.")
    print("-" * 60)

    return preprocessor


# ---------------------------------------------------------------------
# Optional sanity check
# ---------------------------------------------------------------------

def run_preprocessing_sanity_check(
    preprocessor: ColumnTransformer,
    X_train: pd.DataFrame,
    X_test: pd.DataFrame,
) -> None:
    """
    Fit the preprocessor on the training data and transform both train and test.

    This confirms the preprocessing pipeline works before model training.

    Args:
        preprocessor: ColumnTransformer
        X_train: Training feature set
        X_test: Test feature set
    """
    print("Running preprocessing sanity check...")

    X_train_processed = preprocessor.fit_transform(X_train)
    X_test_processed = preprocessor.transform(X_test)

    print(f"Processed X_train shape: {X_train_processed.shape}")
    print(f"Processed X_test shape: {X_test_processed.shape}")
    print("-" * 60)


def main() -> None:
    """
    Run the preprocessing setup workflow for the delayed-order ML project.
    """
    df = load_ml_dataset()
    X, y = split_features_and_target(df)
    numeric_features, categorical_features = identify_column_types(X)

    X_train, X_test, y_train, y_test = create_train_test_split(X, y)

    preprocessor = build_preprocessor(
        numeric_features=numeric_features,
        categorical_features=categorical_features,
    )

    run_preprocessing_sanity_check(
        preprocessor=preprocessor,
        X_train=X_train,
        X_test=X_test,
    )

    print("Preprocessing workflow completed successfully.")


if __name__ == "__main__":
    main()