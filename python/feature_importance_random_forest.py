"""
feature_importance_random_forest.py

Purpose:
    Train the random forest delay prediction model and extract feature importances
    so we can understand which variables contribute most to delayed-delivery risk.

Why this file exists:
    Model performance alone is not enough for a good portfolio project.
    We also want interpretability and business insight.

This script:
    - loads the processed ML dataset
    - rebuilds the same train/test split and preprocessing pipeline
    - trains the random forest model
    - extracts transformed feature names
    - matches them with random forest feature importances
    - prints the top most important features

Input file:
    - data/processed/ml_order_delay_dataset.csv
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


# ---------------------------------------------------------------------
# Project paths
# ---------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ML_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "ml_order_delay_dataset.csv"


def load_ml_dataset() -> pd.DataFrame:
    """Load the processed ML dataset."""
    print("Loading ML dataset...")
    df = pd.read_csv(ML_DATA_PATH)
    print(f"Dataset shape: {df.shape}")
    print("-" * 60)
    return df


def split_features_and_target(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """Split dataframe into predictors and target."""
    X = df.drop(columns=["order_id", "is_delayed"])
    y = df["is_delayed"]
    return X, y


def identify_column_types() -> tuple[list[str], list[str]]:
    """Define numeric and categorical feature lists."""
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
    """Create a stratified train/test split."""
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y,
    )
    return X_train, X_test, y_train, y_test


def build_model_pipeline(
    numeric_features: list[str],
    categorical_features: list[str],
) -> Pipeline:
    """
    Build the same random forest pipeline used in model comparison.
    """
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

    return pipeline


def extract_feature_importance_table(
    pipeline: Pipeline,
    numeric_features: list[str],
) -> pd.DataFrame:
    """
    Extract transformed feature names and match them to feature importances.
    """
    preprocessor = pipeline.named_steps["preprocessor"]
    model = pipeline.named_steps["model"]

    # Numeric feature names stay as-is
    feature_names = list(numeric_features)

    # Extract one-hot encoded categorical names
    cat_transformer = preprocessor.named_transformers_["cat"]
    onehot = cat_transformer.named_steps["onehot"]
    cat_feature_names = list(onehot.get_feature_names_out(["customer_state"]))

    feature_names.extend(cat_feature_names)

    importance_df = pd.DataFrame(
        {
            "feature": feature_names,
            "importance": model.feature_importances_,
        }
    ).sort_values("importance", ascending=False)

    return importance_df


def main() -> None:
    """Train random forest and print feature importances."""
    df = load_ml_dataset()
    X, y = split_features_and_target(df)
    numeric_features, categorical_features = identify_column_types()

    X_train, X_test, y_train, y_test = create_train_test_split(X, y)

    pipeline = build_model_pipeline(
        numeric_features=numeric_features,
        categorical_features=categorical_features,
    )

    print("Training random forest model for feature importance...")
    pipeline.fit(X_train, y_train)
    print("Training completed.")
    print("-" * 60)

    importance_df = extract_feature_importance_table(
        pipeline=pipeline,
        numeric_features=numeric_features,
    )

    print("Top 15 most important features:")
    print(importance_df.head(15).to_string(index=False))
    print("-" * 60)


if __name__ == "__main__":
    main()