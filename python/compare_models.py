from __future__ import annotations

"""
compare_models.py

Purpose:
    Train the two main classification models used in the Olist delayed-delivery
    project and create a final summary comparison of their performance.

Why this file exists:
    The project already includes several separate evaluation steps:
    - confusion matrices
    - ROC curve analysis
    - Precision-Recall curve analysis
    - threshold tuning

    However, a strong portfolio project should also include one final summary
    artifact that combines the main results into a single place.

    This helps answer the key project questions:
    - Which model performed better overall?
    - Which model was more practical for the business problem?
    - Which threshold should be recommended?

What this script does:
    - loads the processed machine learning dataset
    - rebuilds the same train/test split used in prior model scripts
    - rebuilds the Logistic Regression pipeline
    - rebuilds the Random Forest pipeline
    - trains both models
    - computes default-threshold classification metrics
    - computes ROC-AUC and Average Precision
    - evaluates Random Forest at the recommended threshold of 0.40
    - saves a final comparison table as CSV
    - saves a short written summary as Markdown

Input file:
    - data/processed/ml_order_delay_dataset.csv

Output files:
    - outputs/tables/model_comparison_summary.csv
    - outputs/ml/model_results_summary.md
"""

from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


# ---------------------------------------------------------------------
# Project paths
# ---------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ML_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "ml_order_delay_dataset.csv"

OUTPUT_TABLES_DIR = PROJECT_ROOT / "outputs" / "tables"
OUTPUT_ML_DIR = PROJECT_ROOT / "outputs" / "ml"

SUMMARY_CSV_PATH = OUTPUT_TABLES_DIR / "model_comparison_summary.csv"
SUMMARY_MD_PATH = OUTPUT_ML_DIR / "model_results_summary.md"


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
# Training helpers
# ---------------------------------------------------------------------

def train_model(
    pipeline: Pipeline,
    X_train: pd.DataFrame,
    y_train: pd.Series,
    model_name: str,
) -> Pipeline:
    """
    Fit a model pipeline.

    Args:
        pipeline:
            Full scikit-learn pipeline.
        X_train:
            Training feature dataframe.
        y_train:
            Training target series.
        model_name:
            Human-readable model name for terminal output.

    Returns:
        Pipeline:
            Fitted pipeline.
    """
    print(f"Training {model_name}...")
    pipeline.fit(X_train, y_train)
    print(f"{model_name} training completed.")
    print("-" * 60)

    return pipeline


# ---------------------------------------------------------------------
# Metric calculation
# ---------------------------------------------------------------------

def calculate_metrics_at_threshold(
    y_true: pd.Series,
    y_probs,
    threshold: float,
) -> dict[str, float]:
    """
    Calculate delayed-class metrics at a chosen classification threshold.

    Args:
        y_true:
            True class labels.
        y_probs:
            Predicted probabilities for the delayed class.
        threshold:
            Classification threshold.

    Returns:
        dict:
            Precision, recall, F1, predicted delayed rate, ROC-AUC,
            and average precision.
    """
    y_pred = (y_probs >= threshold).astype(int)

    metrics = {
        "threshold": threshold,
        "precision_delayed": round(precision_score(y_true, y_pred, zero_division=0), 4),
        "recall_delayed": round(recall_score(y_true, y_pred, zero_division=0), 4),
        "f1_delayed": round(f1_score(y_true, y_pred, zero_division=0), 4),
        "predicted_delayed_rate": round(float(y_pred.mean()), 4),
        "roc_auc": round(roc_auc_score(y_true, y_probs), 4),
        "average_precision": round(average_precision_score(y_true, y_probs), 4),
    }

    return metrics


def build_summary_table(
    y_test: pd.Series,
    logistic_probs,
    random_forest_probs,
) -> pd.DataFrame:
    """
    Build the final model comparison table.

    The table includes:
    - Logistic Regression at default threshold 0.50
    - Random Forest at default threshold 0.50
    - Random Forest at recommended threshold 0.40

    Args:
        y_test:
            True class labels for the test set.
        logistic_probs:
            Logistic Regression delayed probabilities.
        random_forest_probs:
            Random Forest delayed probabilities.

    Returns:
        pd.DataFrame:
            Final comparison table.
    """
    rows = []

    logistic_default = calculate_metrics_at_threshold(
        y_true=y_test,
        y_probs=logistic_probs,
        threshold=0.50,
    )
    logistic_default["model"] = "Logistic Regression"
    logistic_default["configuration"] = "Default threshold (0.50)"
    rows.append(logistic_default)

    rf_default = calculate_metrics_at_threshold(
        y_true=y_test,
        y_probs=random_forest_probs,
        threshold=0.50,
    )
    rf_default["model"] = "Random Forest"
    rf_default["configuration"] = "Default threshold (0.50)"
    rows.append(rf_default)

    rf_recommended = calculate_metrics_at_threshold(
        y_true=y_test,
        y_probs=random_forest_probs,
        threshold=0.40,
    )
    rf_recommended["model"] = "Random Forest"
    rf_recommended["configuration"] = "Recommended threshold (0.40)"
    rows.append(rf_recommended)

    summary_df = pd.DataFrame(rows)

    ordered_columns = [
        "model",
        "configuration",
        "threshold",
        "precision_delayed",
        "recall_delayed",
        "f1_delayed",
        "predicted_delayed_rate",
        "roc_auc",
        "average_precision",
    ]

    summary_df = summary_df[ordered_columns].copy()

    return summary_df


# ---------------------------------------------------------------------
# Output writers
# ---------------------------------------------------------------------

def save_summary_csv(summary_df: pd.DataFrame) -> None:
    """
    Save the final model comparison table as CSV.

    Args:
        summary_df:
            Final summary table.
    """
    OUTPUT_TABLES_DIR.mkdir(parents=True, exist_ok=True)
    summary_df.to_csv(SUMMARY_CSV_PATH, index=False)

    print(f"Saved model comparison summary CSV: {SUMMARY_CSV_PATH}")
    print("-" * 60)


def build_markdown_summary(summary_df: pd.DataFrame) -> str:
    """
    Build a short human-readable markdown summary of the model comparison.

    Args:
        summary_df:
            Final summary table.

    Returns:
        str:
            Markdown text.
    """
    logistic_row = summary_df[
        (summary_df["model"] == "Logistic Regression")
        & (summary_df["configuration"] == "Default threshold (0.50)")
    ].iloc[0]

    rf_default_row = summary_df[
        (summary_df["model"] == "Random Forest")
        & (summary_df["configuration"] == "Default threshold (0.50)")
    ].iloc[0]

    rf_recommended_row = summary_df[
        (summary_df["model"] == "Random Forest")
        & (summary_df["configuration"] == "Recommended threshold (0.40)")
    ].iloc[0]

    markdown_text = f"""# Model Results Summary

## Final Model Comparison

This summary brings together the main machine learning results from the Olist delayed-delivery prediction project.

### Logistic Regression (default threshold = 0.50)
- Precision (Delayed): {logistic_row['precision_delayed']:.4f}
- Recall (Delayed): {logistic_row['recall_delayed']:.4f}
- F1-score (Delayed): {logistic_row['f1_delayed']:.4f}
- ROC-AUC: {logistic_row['roc_auc']:.4f}
- Average Precision: {logistic_row['average_precision']:.4f}

### Random Forest (default threshold = 0.50)
- Precision (Delayed): {rf_default_row['precision_delayed']:.4f}
- Recall (Delayed): {rf_default_row['recall_delayed']:.4f}
- F1-score (Delayed): {rf_default_row['f1_delayed']:.4f}
- ROC-AUC: {rf_default_row['roc_auc']:.4f}
- Average Precision: {rf_default_row['average_precision']:.4f}

### Random Forest (recommended threshold = 0.40)
- Precision (Delayed): {rf_recommended_row['precision_delayed']:.4f}
- Recall (Delayed): {rf_recommended_row['recall_delayed']:.4f}
- F1-score (Delayed): {rf_recommended_row['f1_delayed']:.4f}
- Predicted Delayed Rate: {rf_recommended_row['predicted_delayed_rate']:.4f}
- ROC-AUC: {rf_recommended_row['roc_auc']:.4f}
- Average Precision: {rf_recommended_row['average_precision']:.4f}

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
"""

    return markdown_text


def save_markdown_summary(markdown_text: str) -> None:
    """
    Save the markdown summary to disk.

    Args:
        markdown_text:
            Final markdown summary text.
    """
    OUTPUT_ML_DIR.mkdir(parents=True, exist_ok=True)

    with open(SUMMARY_MD_PATH, "w", encoding="utf-8") as f:
        f.write(markdown_text)

    print(f"Saved model results summary markdown: {SUMMARY_MD_PATH}")
    print("-" * 60)


# ---------------------------------------------------------------------
# Main workflow
# ---------------------------------------------------------------------

def main() -> None:
    """
    Run the final model comparison workflow.
    """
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

    logistic_pipeline = train_model(
        pipeline=logistic_pipeline,
        X_train=X_train,
        y_train=y_train,
        model_name="Logistic Regression",
    )
    random_forest_pipeline = train_model(
        pipeline=random_forest_pipeline,
        X_train=X_train,
        y_train=y_train,
        model_name="Random Forest",
    )

    logistic_probs = logistic_pipeline.predict_proba(X_test)[:, 1]
    random_forest_probs = random_forest_pipeline.predict_proba(X_test)[:, 1]

    summary_df = build_summary_table(
        y_test=y_test,
        logistic_probs=logistic_probs,
        random_forest_probs=random_forest_probs,
    )

    print("Final model comparison summary:")
    print(summary_df.to_string(index=False))
    print("-" * 60)

    save_summary_csv(summary_df)

    markdown_text = build_markdown_summary(summary_df)
    save_markdown_summary(markdown_text)

    print("Final model comparison workflow completed successfully.")


if __name__ == "__main__":
    main()