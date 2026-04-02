"""
build_ml_dataset.py

Purpose:
    Build a machine learning dataset to predict whether a delivered Olist order
    was delayed or delivered on time.

ML target:
    is_delayed = 1 if order_delivered_customer_date > order_estimated_delivery_date
    is_delayed = 0 otherwise

Unit of observation:
    One delivered order = one row

Why this script exists:
    The raw Olist data lives in multiple CSV files at different levels:
    - orders level
    - order-items level
    - payments level
    - customers level

    For machine learning, we need one clean, order-level table with:
    - a clearly defined target
    - aggregated order-item and payment features
    - safe engineered features that do not leak the future outcome

Input files:
    - data/raw/olist_orders_dataset.csv
    - data/raw/olist_order_items_dataset.csv
    - data/raw/olist_order_payments_dataset.csv
    - data/raw/olist_customers_dataset.csv

Output file:
    - data/processed/ml_order_delay_dataset.csv
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


# ---------------------------------------------------------------------
# Project paths
# ---------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_PATH = PROCESSED_DATA_DIR / "ml_order_delay_dataset.csv"


# ---------------------------------------------------------------------
# File paths
# ---------------------------------------------------------------------

ORDERS_PATH = RAW_DATA_DIR / "olist_orders_dataset.csv"
ORDER_ITEMS_PATH = RAW_DATA_DIR / "olist_order_items_dataset.csv"
PAYMENTS_PATH = RAW_DATA_DIR / "olist_order_payments_dataset.csv"
CUSTOMERS_PATH = RAW_DATA_DIR / "olist_customers_dataset.csv"


# ---------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------

def load_raw_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Load the raw CSV files needed for the first ML dataset.

    Returns:
        Tuple of:
        - orders
        - order_items
        - payments
        - customers
    """
    print("Loading raw CSV files...")

    orders = pd.read_csv(
        ORDERS_PATH,
        parse_dates=[
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ],
    )

    order_items = pd.read_csv(
        ORDER_ITEMS_PATH,
        parse_dates=["shipping_limit_date"],
    )

    payments = pd.read_csv(PAYMENTS_PATH)
    customers = pd.read_csv(CUSTOMERS_PATH)

    print(f"orders shape: {orders.shape}")
    print(f"order_items shape: {order_items.shape}")
    print(f"payments shape: {payments.shape}")
    print(f"customers shape: {customers.shape}")
    print("-" * 60)

    return orders, order_items, payments, customers


def filter_valid_delivered_orders(orders: pd.DataFrame) -> pd.DataFrame:
    """
    Keep only delivered orders with the dates needed to define the target.

    We need:
    - order_status == 'delivered'
    - order_delivered_customer_date not null
    - order_estimated_delivery_date not null

    Args:
        orders: Raw orders dataframe.

    Returns:
        Filtered orders dataframe.
    """
    print("Filtering to valid delivered orders...")

    filtered = orders.loc[
        (orders["order_status"] == "delivered")
        & (orders["order_delivered_customer_date"].notna())
        & (orders["order_estimated_delivery_date"].notna())
        & (orders["order_purchase_timestamp"].notna())
    ].copy()

    print(f"Orders before filtering: {len(orders):,}")
    print(f"Orders after filtering: {len(filtered):,}")
    print("-" * 60)

    return filtered


def create_target_and_time_features(orders: pd.DataFrame) -> pd.DataFrame:
    """
    Create the binary target and safe time-based engineered features.

    Target:
        is_delayed = 1 if delivered after estimated date
        is_delayed = 0 otherwise

    Safe features:
        purchase_year
        purchase_month
        purchase_dayofweek
        purchase_hour
        approval_delay_hours
        carrier_delay_hours
        estimated_delivery_days

    Args:
        orders: Filtered delivered orders dataframe.

    Returns:
        Orders dataframe with target and new features.
    """
    print("Creating target and time-based features...")

    df = orders.copy()

    # -----------------------------
    # Target
    # -----------------------------
    df["is_delayed"] = (
        df["order_delivered_customer_date"] > df["order_estimated_delivery_date"]
    ).astype(int)

    # -----------------------------
    # Purchase time features
    # -----------------------------
    df["purchase_year"] = df["order_purchase_timestamp"].dt.year
    df["purchase_month"] = df["order_purchase_timestamp"].dt.month
    df["purchase_dayofweek"] = df["order_purchase_timestamp"].dt.dayofweek
    df["purchase_hour"] = df["order_purchase_timestamp"].dt.hour

    # -----------------------------
    # Process timing features
    # -----------------------------
    # Approval delay: purchase -> approval
    df["approval_delay_hours"] = (
        (df["order_approved_at"] - df["order_purchase_timestamp"]).dt.total_seconds()
        / 3600
    )

    # Carrier delay: approval -> delivered to carrier
    df["carrier_delay_hours"] = (
        (df["order_delivered_carrier_date"] - df["order_approved_at"]).dt.total_seconds()
        / 3600
    )

    # Estimated delivery window: purchase -> estimated delivery date
    df["estimated_delivery_days"] = (
        (df["order_estimated_delivery_date"] - df["order_purchase_timestamp"]).dt.total_seconds()
        / 86400
    )

    # Replace impossible negative values with missing
    # Negative timing values can happen due to data quality quirks.
    timing_cols = [
        "approval_delay_hours",
        "carrier_delay_hours",
        "estimated_delivery_days",
    ]

    for col in timing_cols:
        df.loc[df[col] < 0, col] = pd.NA

    print("Target distribution:")
    print(df["is_delayed"].value_counts(dropna=False))
    print("-" * 60)

    return df


def build_order_item_features(order_items: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate order_items to the order level.

    Features created:
        item_count
        seller_count
        total_price
        total_freight_value
        avg_item_price

    Args:
        order_items: Raw order_items dataframe.

    Returns:
        Order-level aggregated order_items dataframe.
    """
    print("Building order-item aggregated features...")

    grouped = (
        order_items.groupby("order_id")
        .agg(
            item_count=("order_item_id", "count"),
            seller_count=("seller_id", "nunique"),
            total_price=("price", "sum"),
            total_freight_value=("freight_value", "sum"),
            avg_item_price=("price", "mean"),
        )
        .reset_index()
    )

    print(f"Order-item feature table shape: {grouped.shape}")
    print("-" * 60)

    return grouped


def build_payment_features(payments: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate payments to the order level.

    Features created:
        payment_count
        payment_total
        max_installments

    Args:
        payments: Raw payments dataframe.

    Returns:
        Order-level aggregated payments dataframe.
    """
    print("Building payment aggregated features...")

    grouped = (
        payments.groupby("order_id")
        .agg(
            payment_count=("payment_sequential", "count"),
            payment_total=("payment_value", "sum"),
            max_installments=("payment_installments", "max"),
        )
        .reset_index()
    )

    print(f"Payment feature table shape: {grouped.shape}")
    print("-" * 60)

    return grouped


def prepare_customer_features(customers: pd.DataFrame) -> pd.DataFrame:
    """
    Keep only the customer fields needed for the first ML dataset.

    For now we keep:
        customer_id
        customer_state

    Args:
        customers: Raw customers dataframe.

    Returns:
        Reduced customers dataframe.
    """
    print("Preparing customer features...")

    reduced = customers[["customer_id", "customer_state"]].copy()

    print(f"Customer feature table shape: {reduced.shape}")
    print("-" * 60)

    return reduced


def assemble_ml_dataset(
    orders: pd.DataFrame,
    item_features: pd.DataFrame,
    payment_features: pd.DataFrame,
    customer_features: pd.DataFrame,
) -> pd.DataFrame:
    """
    Merge all order-level and customer-level features into one ML dataset.

    Args:
        orders: Filtered and feature-engineered orders dataframe.
        item_features: Aggregated order_items features.
        payment_features: Aggregated payments features.
        customer_features: Reduced customer feature dataframe.

    Returns:
        Final assembled ML dataframe.
    """
    print("Assembling final ML dataset...")

    df = orders.merge(item_features, on="order_id", how="left")
    df = df.merge(payment_features, on="order_id", how="left")
    df = df.merge(customer_features, on="customer_id", how="left")

    final_columns = [
        "order_id",
        "is_delayed",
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
        "customer_state",
    ]

    df = df[final_columns].copy()

    print(f"Final ML dataset shape: {df.shape}")
    print("-" * 60)

    return df


def run_quality_checks(df: pd.DataFrame) -> None:
    """
    Print basic quality checks for the final ML dataset.

    Checks:
    - shape
    - duplicate order_id count
    - null counts
    - target balance

    Args:
        df: Final ML dataset.
    """
    print("Running quality checks...")
    print(f"Dataset shape: {df.shape}")

    duplicate_order_ids = df["order_id"].duplicated().sum()
    print(f"Duplicate order_id rows: {duplicate_order_ids}")

    print("\nMissing values by column:")
    print(df.isna().sum().sort_values(ascending=False))

    print("\nTarget balance:")
    print(df["is_delayed"].value_counts(normalize=False))
    print("\nTarget share:")
    print((df["is_delayed"].value_counts(normalize=True) * 100).round(2))

    print("-" * 60)


def save_dataset(df: pd.DataFrame) -> None:
    """
    Save the final ML dataset to the processed data folder.

    Args:
        df: Final ML dataset.
    """
    print(f"Saving ML dataset to: {OUTPUT_PATH}")
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)
    print("Save completed.")
    print("-" * 60)


def main() -> None:
    """
    Build and save the order-delay ML dataset.
    """
    orders, order_items, payments, customers = load_raw_data()

    orders = filter_valid_delivered_orders(orders)
    orders = create_target_and_time_features(orders)

    item_features = build_order_item_features(order_items)
    payment_features = build_payment_features(payments)
    customer_features = prepare_customer_features(customers)

    ml_df = assemble_ml_dataset(
        orders=orders,
        item_features=item_features,
        payment_features=payment_features,
        customer_features=customer_features,
    )

    run_quality_checks(ml_df)
    save_dataset(ml_df)

    print("ML dataset build finished successfully.")


if __name__ == "__main__":
    main()