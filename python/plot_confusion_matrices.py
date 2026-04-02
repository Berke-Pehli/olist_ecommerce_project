from __future__ import annotations

"""
plot_confusion_matrices.py

Purpose:
    Train the two main classification models used in the Olist delayed-delivery
    project and save confusion matrix charts for both models.

Why this file exists:
    In an imbalanced classification project, evaluation should go beyond a single
    summary metric such as accuracy or ROC-AUC.

    The confusion matrix helps us answer more practical questions:
    - How many delayed orders were correctly detected?
    - How many delayed orders were missed?
    - How many on-time orders were incorrectly flagged as delayed?

    This makes the evaluation much more business-friendly and helps compare
    the tradeoff between:
    - catching more delayed orders
    - avoiding too many false alarms

What this script does:
    - loads the processed machine learning dataset
    - rebuilds the same train/test split used in prior model scripts
    - rebuilds the Logistic Regression pipeline
    - rebuilds the Random Forest pipeline
    - generates predictions on the test set
    - creates one confusion matrix chart for each model
    - saves both charts to outputs/charts/

Input file:
    - data/processed/ml_order_delay_dataset.csv

Output files:
    - outputs/charts/confusion_matrix_logistic_regression.png
    - outputs/charts/confusion_matrix_random_forest.png
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import ConfusionMatrixDisplay, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


# ---------------------------------------------------------------------
# Project paths
# ---------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ML_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "ml_order_delay_dataset.csv"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "charts"

LOGISTIC_OUTPUT_PATH = OUTPUT_DIR / "confusion_matrix_logistic_regression.png"
RANDOM_FOREST_OUTPUT_PATH = OUTPUT_DIR / "confusion_matrix_random_forest.png"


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
# Plotting
# ---------------------------------------------------------------------

def save_confusion_matrix_plot(
    y_true: pd.Series,
    y_pred: pd.Series,
    title: str,
    output_path: Path,
) -> None:
    """
    Create and save a confusion matrix chart.

    Args:
        y_true:
            Actual target values.
        y_pred:
            Predicted class labels.
        title:
            Plot title.
        output_path:
            Path where the image should be saved.
    """
    cm = confusion_matrix(y_true, y_pred)

    fig, ax = plt.subplots(figsize=(6, 5))

    display = ConfusionMatrixDisplay(
        confusion_matrix=cm,
        display_labels=["On Time / Early", "Delayed"],
    )
    display.plot(ax=ax, values_format="d", colorbar=False)

    ax.set_title(title)
    plt.tight_layout()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"Saved confusion matrix: {output_path}")


# ---------------------------------------------------------------------
# Main workflow
# ---------------------------------------------------------------------

def main() -> None:
    """
    Run the confusion matrix workflow for both models.

    Workflow:
    1. Load the ML dataset
    2. Split features and target
    3. Create train/test split
    4. Train Logistic Regression
    5. Save Logistic Regression confusion matrix
    6. Train Random Forest
    7. Save Random Forest confusion matrix
    """
    df = load_ml_dataset()
    X, y = split_features_and_target(df)
    numeric_features, categorical_features = identify_column_types()

    X_train, X_test, y_train, y_test = create_train_test_split(X, y)

    print("Training Logistic Regression...")
    logistic_pipeline = build_logistic_pipeline(
        numeric_features=numeric_features,
        categorical_features=categorical_features,
    )
    logistic_pipeline.fit(X_train, y_train)
    logistic_preds = logistic_pipeline.predict(X_test)

    save_confusion_matrix_plot(
        y_true=y_test,
        y_pred=logistic_preds,
        title="Confusion Matrix - Logistic Regression",
        output_path=LOGISTIC_OUTPUT_PATH,
    )

    print("-" * 60)

    print("Training Random Forest...")
    random_forest_pipeline = build_random_forest_pipeline(
        numeric_features=numeric_features,
        categorical_features=categorical_features,
    )
    random_forest_pipeline.fit(X_train, y_train)
    random_forest_preds = random_forest_pipeline.predict(X_test)

    save_confusion_matrix_plot(
        y_true=y_test,
        y_pred=random_forest_preds,
        title="Confusion Matrix - Random Forest",
        output_path=RANDOM_FOREST_OUTPUT_PATH,
    )

    print("-" * 60)
    print("Confusion matrix plots created successfully.")


if __name__ == "__main__":
    main()