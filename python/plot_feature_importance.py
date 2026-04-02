"""
plot_feature_importance.py

Purpose:
    Create a clean horizontal bar chart of the top random forest feature
    importances for the Olist delayed delivery prediction project.

Why this file exists:
    A markdown summary is useful for interpretation, but a visual chart is much
    better for GitHub presentation, README screenshots, and project reporting.

Output file:
    - outputs/charts/random_forest_feature_importance_top15.png
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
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
CHARTS_DIR = PROJECT_ROOT / "outputs" / "charts"
OUTPUT_PATH = CHARTS_DIR / "random_forest_feature_importance_top15.png"


# ---------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------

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
    """Build the same random forest pipeline used in training."""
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
    """Extract transformed feature names and match them to feature importances."""
    preprocessor = pipeline.named_steps["preprocessor"]
    model = pipeline.named_steps["model"]

    feature_names = list(numeric_features)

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


def make_display_labels(series: pd.Series) -> pd.Series:
    """
    Turn raw feature names into cleaner display labels for the chart.
    """
    return (
        series.str.replace("customer_state_", "Customer state: ", regex=False)
              .str.replace("_", " ", regex=False)
              .str.title()
    )


def plot_feature_importance(importance_df: pd.DataFrame) -> None:
    """
    Plot and save the top 15 feature importances.
    """
    top15 = importance_df.head(15).copy()
    top15 = top15.sort_values("importance", ascending=True)
    top15["display_feature"] = make_display_labels(top15["feature"])

    CHARTS_DIR.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(12, 8))
    plt.barh(top15["display_feature"], top15["importance"])
    plt.xlabel("Feature Importance")
    plt.ylabel("Feature")
    plt.title("Random Forest Feature Importance — Top 15")
    plt.grid(axis="x", linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig(OUTPUT_PATH, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"Chart saved to: {OUTPUT_PATH}")
    print("-" * 60)


def main() -> None:
    """Train model and save feature importance chart."""
    df = load_ml_dataset()
    X, y = split_features_and_target(df)
    numeric_features, categorical_features = identify_column_types()
    X_train, X_test, y_train, y_test = create_train_test_split(X, y)

    pipeline = build_model_pipeline(
        numeric_features=numeric_features,
        categorical_features=categorical_features,
    )

    print("Training random forest model for plotting...")
    pipeline.fit(X_train, y_train)
    print("Training completed.")
    print("-" * 60)

    importance_df = extract_feature_importance_table(
        pipeline=pipeline,
        numeric_features=numeric_features,
    )

    print("Top 15 feature importances:")
    print(importance_df.head(15).to_string(index=False))
    print("-" * 60)

    plot_feature_importance(importance_df)

    print("Feature importance plotting workflow completed successfully.")


if __name__ == "__main__":
    main()