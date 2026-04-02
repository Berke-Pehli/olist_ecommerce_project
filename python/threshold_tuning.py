from __future__ import annotations

"""
threshold_tuning.py

Purpose:
    Train the two main classification models used in the Olist delayed-delivery
    project and compare their classification performance across multiple
    probability thresholds.

Why this file exists:
    By default, classification models usually convert predicted probabilities
    into class labels using a threshold of 0.50.

    However, the default threshold is not always the best business choice.
    In this project, we want to understand how the models behave when we change
    that cutoff.

    This helps answer questions such as:
    - What happens if we try to catch more delayed orders?
    - What happens if we want fewer false alarms?
    - Which threshold gives the best balance between precision and recall?

What this script does:
    - loads the processed machine learning dataset
    - rebuilds the same train/test split used in prior model scripts
    - rebuilds the Logistic Regression pipeline
    - rebuilds the Random Forest pipeline
    - generates predicted probabilities on the test set
    - evaluates both models at several probability thresholds
    - calculates precision, recall, F1-score, and predicted positive rate
    - saves the results as a CSV table

Input file:
    - data/processed/ml_order_delay_dataset.csv

Output file:
    - outputs/tables/threshold_tuning_results.csv
"""

from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


# ---------------------------------------------------------------------
# Project paths
# ---------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ML_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "ml_order_delay_dataset.csv"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "tables"
OUTPUT_PATH = OUTPUT_DIR / "threshold_tuning_results.csv"


# ---------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------

def load_ml_dataset() -> pd.DataFrame:
    """
    Load the processed order-level machine learning dataset.

    Returns:
        pd.DataFrame:
            The processed dataset used for delayed-delivery prediction.
    """
    print("Loading ML dataset...")
    df = pd.read_csv(ML_DATA_PATH)

    print(f"Dataset shape: {df.shape}")
    print("-" * 60)

    return df


# ---------------------------------------------------------------------
# Feature and target setup
# ---------------------------------------------------------------------

def split_features_and_target(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """
    Split the dataset into predictor variables (X) and target variable (y).

    We remove:
    - order_id because it is only an identifier
    - is_delayed because it is the target variable

    Args:
        df:
            Full machine learning dataframe.

    Returns:
        tuple:
            X = feature dataframe
            y = target series
    """
    X = df.drop(columns=["order_id", "is_delayed"])
    y = df["is_delayed"]

    print(f"X shape: {X.shape}")
    print(f"y shape: {y.shape}")
    print("-" * 60)

    return X, y


def identify_column_types() -> tuple[list[str], list[str]]:
    """
    Define which columns are numeric and which are categorical.

    Returns:
        tuple:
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


# ---------------------------------------------------------------------
# Train/test split
# ---------------------------------------------------------------------

def create_train_test_split(
    X: pd.DataFrame,
    y: pd.Series,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    """
    Create a stratified train/test split.

    Args:
        X:
            Feature dataframe.
        y:
            Target series.

    Returns:
        tuple:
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
# Pipeline builders
# ---------------------------------------------------------------------

def build_logistic_pipeline(
    numeric_features: list[str],
    categorical_features: list[str],
) -> Pipeline:
    """
    Build the Logistic Regression pipeline.

    Returns:
        Pipeline:
            Full scikit-learn pipeline for Logistic Regression.
    """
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

    model = LogisticRegression(
        random_state=42,
        max_iter=1000,
        class_weight="balanced",
    )

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", model),
        ]
    )

    return pipeline


def build_random_forest_pipeline(
    numeric_features: list[str],
    categorical_features: list[str],
) -> Pipeline:
    """
    Build the Random Forest pipeline.

    Returns:
        Pipeline:
            Full scikit-learn pipeline for Random Forest.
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


# ---------------------------------------------------------------------
# Model training
# ---------------------------------------------------------------------

def train_and_get_probabilities(
    pipeline: Pipeline,
    X_train: pd.DataFrame,
    y_train: pd.Series,
    X_test: pd.DataFrame,
    model_name: str,
):
    """
    Train a model pipeline and return predicted probabilities for the
    delayed class on the test set.

    Args:
        pipeline:
            Full scikit-learn pipeline.
        X_train:
            Training feature dataframe.
        y_train:
            Training target series.
        X_test:
            Test feature dataframe.
        model_name:
            Human-readable model name for terminal output.

    Returns:
        Predicted probabilities for class 1 (delayed).
    """
    print(f"Training {model_name}...")
    pipeline.fit(X_train, y_train)

    y_pred_proba = pipeline.predict_proba(X_test)[:, 1]

    print(f"{model_name} training completed.")
    print("-" * 60)

    return y_pred_proba


# ---------------------------------------------------------------------
# Threshold evaluation
# ---------------------------------------------------------------------

def evaluate_thresholds(
    y_true: pd.Series,
    y_probs,
    model_name: str,
    thresholds: list[float],
) -> pd.DataFrame:
    """
    Evaluate one model across multiple probability thresholds.

    Metrics calculated:
    - precision
    - recall
    - F1-score
    - predicted positive rate

    Args:
        y_true:
            True class labels.
        y_probs:
            Predicted probabilities for the delayed class.
        model_name:
            Human-readable model name.
        thresholds:
            List of thresholds to test.

    Returns:
        pd.DataFrame:
            A table of threshold-level performance metrics.
    """
    results = []

    for threshold in thresholds:
        y_pred = (y_probs >= threshold).astype(int)

        precision = precision_score(y_true, y_pred, zero_division=0)
        recall = recall_score(y_true, y_pred, zero_division=0)
        f1 = f1_score(y_true, y_pred, zero_division=0)
        predicted_positive_rate = y_pred.mean()

        results.append(
            {
                "model": model_name,
                "threshold": threshold,
                "precision_delayed": round(precision, 4),
                "recall_delayed": round(recall, 4),
                "f1_delayed": round(f1, 4),
                "predicted_delayed_rate": round(predicted_positive_rate, 4),
            }
        )

    return pd.DataFrame(results)


def save_results(results_df: pd.DataFrame) -> None:
    """
    Save the threshold tuning results to CSV.

    Args:
        results_df:
            Final combined threshold comparison table.
    """
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    results_df.to_csv(OUTPUT_PATH, index=False)

    print(f"Saved threshold tuning results: {OUTPUT_PATH}")
    print("-" * 60)


# ---------------------------------------------------------------------
# Main workflow
# ---------------------------------------------------------------------

def main() -> None:
    """
    Run the threshold tuning workflow for both models.
    """
    thresholds = [0.20, 0.30, 0.40, 0.50, 0.60]

    df = load_ml_dataset()
    X, y = split_features_and_target(df)
    numeric_features, categorical_features = identify_column_types()

    X_train, X_test, y_train, y_test = create_train_test_split(X, y)

    logistic_pipeline = build_logistic_pipeline(
        numeric_features=numeric_features,
        categorical_features=categorical_features,
    )
    random_forest_pipeline = build_random_forest_pipeline(
        numeric_features=numeric_features,
        categorical_features=categorical_features,
    )

    logistic_probs = train_and_get_probabilities(
        pipeline=logistic_pipeline,
        X_train=X_train,
        y_train=y_train,
        X_test=X_test,
        model_name="Logistic Regression",
    )

    random_forest_probs = train_and_get_probabilities(
        pipeline=random_forest_pipeline,
        X_train=X_train,
        y_train=y_train,
        X_test=X_test,
        model_name="Random Forest",
    )

    logistic_results = evaluate_thresholds(
        y_true=y_test,
        y_probs=logistic_probs,
        model_name="Logistic Regression",
        thresholds=thresholds,
    )

    random_forest_results = evaluate_thresholds(
        y_true=y_test,
        y_probs=random_forest_probs,
        model_name="Random Forest",
        thresholds=thresholds,
    )

    final_results = pd.concat(
        [logistic_results, random_forest_results],
        ignore_index=True,
    )

    final_results = final_results.sort_values(
        by=["model", "threshold"],
        ascending=[True, True],
    )

    print("Threshold tuning results:")
    print(final_results.to_string(index=False))
    print("-" * 60)

    save_results(final_results)

    print("Threshold tuning workflow completed successfully.")


if __name__ == "__main__":
    main()