from __future__ import annotations

"""
plot_precision_recall_curves.py

Purpose:
    Train the two main classification models used in the Olist delayed-delivery
    project and save a Precision-Recall curve comparison chart.

Why this file exists:
    In imbalanced classification problems, ROC curves are useful, but they do
    not always tell the full story. Precision-Recall curves are often more
    informative when the positive class is relatively rare.

    In this project, delayed orders are the minority class. That means we want
    to understand not only whether the model can rank cases well, but also:

    - when the model predicts a delay, how often is it correct?
    - how many of the true delayed orders does the model capture?

    Precision-Recall curves help us evaluate that tradeoff across many possible
    decision thresholds.

What this script does:
    - loads the processed machine learning dataset
    - rebuilds the same train/test split used in prior model scripts
    - rebuilds the Logistic Regression pipeline
    - rebuilds the Random Forest pipeline
    - generates predicted probabilities on the test set
    - computes Precision-Recall curve coordinates for both models
    - computes average precision for both models
    - saves one comparison chart to outputs/charts/

Input file:
    - data/processed/ml_order_delay_dataset.csv

Output file:
    - outputs/charts/precision_recall_curve_comparison.png
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, precision_recall_curve
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


# ---------------------------------------------------------------------
# Project paths
# ---------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ML_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "ml_order_delay_dataset.csv"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "charts"
PR_OUTPUT_PATH = OUTPUT_DIR / "precision_recall_curve_comparison.png"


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

    Why this matters:
        Different column types need different preprocessing steps.
        For example:
        - numeric columns may need median imputation and scaling
        - categorical columns may need imputation and one-hot encoding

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

    Why stratify:
        The delayed class is much smaller than the on-time class.
        Stratification helps preserve a similar class ratio in both
        training and test sets.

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

    Pipeline structure:
    - numeric data:
        median imputation + standard scaling
    - categorical data:
        most frequent imputation + one-hot encoding
    - model:
        Logistic Regression with class balancing

    Why class_weight='balanced':
        Delayed orders are the minority class, so balancing helps the model
        pay more attention to them.

    Args:
        numeric_features:
            List of numeric feature names.
        categorical_features:
            List of categorical feature names.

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

    Pipeline structure:
    - numeric data:
        median imputation
    - categorical data:
        most frequent imputation + one-hot encoding
    - model:
        Random Forest with class balancing

    Why no scaling here:
        Tree-based models such as Random Forest do not require standard scaling.

    Args:
        numeric_features:
            List of numeric feature names.
        categorical_features:
            List of categorical feature names.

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
# Model training and probability generation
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
# Plotting
# ---------------------------------------------------------------------

def save_precision_recall_curve_plot(
    y_test: pd.Series,
    logistic_probs,
    random_forest_probs,
) -> None:
    """
    Compute Precision-Recall curves and save one comparison plot for both models.

    Args:
        y_test:
            True delayed/on-time labels for the test set.
        logistic_probs:
            Predicted delayed probabilities from Logistic Regression.
        random_forest_probs:
            Predicted delayed probabilities from Random Forest.
    """
    logistic_precision, logistic_recall, _ = precision_recall_curve(y_test, logistic_probs)
    rf_precision, rf_recall, _ = precision_recall_curve(y_test, random_forest_probs)

    logistic_ap = average_precision_score(y_test, logistic_probs)
    rf_ap = average_precision_score(y_test, random_forest_probs)

    positive_class_share = y_test.mean()

    fig, ax = plt.subplots(figsize=(7, 6))

    ax.plot(
        logistic_recall,
        logistic_precision,
        label=f"Logistic Regression (AP = {logistic_ap:.4f})",
    )
    ax.plot(
        rf_recall,
        rf_precision,
        label=f"Random Forest (AP = {rf_ap:.4f})",
    )
    ax.axhline(
        y=positive_class_share,
        linestyle="--",
        label=f"Baseline Positive Rate = {positive_class_share:.4f}",
    )

    ax.set_title("Precision-Recall Curve Comparison")
    ax.set_xlabel("Recall")
    ax.set_ylabel("Precision")
    ax.legend(loc="upper right")

    plt.tight_layout()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    plt.savefig(PR_OUTPUT_PATH, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"Saved Precision-Recall curve plot: {PR_OUTPUT_PATH}")
    print(f"Logistic Regression Average Precision: {logistic_ap:.4f}")
    print(f"Random Forest Average Precision: {rf_ap:.4f}")
    print(f"Positive class baseline: {positive_class_share:.4f}")
    print("-" * 60)


# ---------------------------------------------------------------------
# Main workflow
# ---------------------------------------------------------------------

def main() -> None:
    """
    Run the Precision-Recall curve workflow for both models.

    Workflow:
    1. Load the ML dataset
    2. Split features and target
    3. Create train/test split
    4. Train Logistic Regression and get delayed probabilities
    5. Train Random Forest and get delayed probabilities
    6. Compute Precision-Recall curves and save one comparison chart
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

    save_precision_recall_curve_plot(
        y_test=y_test,
        logistic_probs=logistic_probs,
        random_forest_probs=random_forest_probs,
    )

    print("Precision-Recall curve workflow completed successfully.")


if __name__ == "__main__":
    main()