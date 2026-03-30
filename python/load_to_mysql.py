"""
load_to_mysql.py

Purpose:
    Load Olist CSV files into MySQL tables in a controlled and reproducible way.

Why this file exists:
    GUI import tools can silently skip rows or behave inconsistently. This script
    uses pandas and SQLAlchemy to load CSV data into MySQL more reliably.

What this script does:
    - reads database credentials from a local .env file
    - connects to the local MySQL database
    - reads a selected CSV file
    - optionally clears the target table before loading
    - inserts the rows into the specified MySQL table
    - prints row counts before and after loading

How to use:
    Run from the project root:

        python3 python/load_to_mysql.py sellers --replace
        python3 python/load_to_mysql.py product_category_translation --replace
        python3 python/load_to_mysql.py orders --replace
        python3 python/load_to_mysql.py order_items --replace
        python3 python/load_to_mysql.py payments --replace
        python3 python/load_to_mysql.py reviews --replace

Environment variables required in .env:
    MYSQL_USERNAME
    MYSQL_PASSWORD
    MYSQL_HOST
    MYSQL_PORT
    MYSQL_DATABASE
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


# ---------------------------------------------------------------------
# Paths and environment setup
# ---------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
ENV_PATH = PROJECT_ROOT / ".env"

load_dotenv(dotenv_path=ENV_PATH)


# ---------------------------------------------------------------------
# Table-to-file mapping
# ---------------------------------------------------------------------

TABLE_FILE_MAP = {
    "sellers": "olist_sellers_dataset.csv",
    "product_category_translation": "product_category_name_translation.csv",
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
}


def get_mysql_config() -> dict[str, str | int]:
    """
    Read MySQL connection settings from the local .env file.

    Raises:
        ValueError: if one or more required environment variables are missing.
    """
    config = {
        "username": os.getenv("MYSQL_USERNAME"),
        "password": os.getenv("MYSQL_PASSWORD"),
        "host": os.getenv("MYSQL_HOST"),
        "port": os.getenv("MYSQL_PORT"),
        "database": os.getenv("MYSQL_DATABASE"),
    }

    missing = [key for key, value in config.items() if not value]
    if missing:
        raise ValueError(
            "Missing required environment variables in .env: "
            + ", ".join(missing)
        )

    config["port"] = int(config["port"])
    return config


def get_engine():
    """Create and return a SQLAlchemy engine for the local MySQL database."""
    cfg = get_mysql_config()

    connection_url = URL.create(
        drivername="mysql+pymysql",
        username=cfg["username"],
        password=cfg["password"],
        host=cfg["host"],
        port=cfg["port"],
        database=cfg["database"],
        query={"charset": "utf8mb4"},
    )

    return create_engine(connection_url)


def read_csv_for_table(table_name: str) -> pd.DataFrame:
    """Read and preprocess the CSV file corresponding to the given table name."""
    if table_name not in TABLE_FILE_MAP:
        raise ValueError(
            f"Unsupported table '{table_name}'. "
            f"Choose one of: {', '.join(TABLE_FILE_MAP.keys())}"
        )

    csv_path = RAW_DATA_DIR / TABLE_FILE_MAP[table_name]
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    print(f"Reading CSV for table '{table_name}'...")
    print(f"CSV path: {csv_path}")

    df = pd.read_csv(csv_path)

    if table_name == "reviews":
        datetime_cols = ["review_creation_date", "review_answer_timestamp"]
        for col in datetime_cols:
            df[col] = pd.to_datetime(df[col], errors="coerce")

        text_cols = ["review_comment_title", "review_comment_message"]
        for col in text_cols:
            df[col] = (
                df[col]
                .astype("string")
                .str.replace("\x00", "", regex=False)
                .str.strip()
            )

    print(f"Rows in CSV: {len(df)}")
    print("Columns:", list(df.columns))
    return df


def get_row_count(engine, table_name: str) -> int:
    """Return the current row count of a MySQL table."""
    query = text(f"SELECT COUNT(*) AS cnt FROM {table_name}")
    with engine.connect() as conn:
        result = conn.execute(query).scalar()
    return int(result)


def delete_table_rows(engine, table_name: str) -> None:
    """
    Delete all rows from the target table.

    Why DELETE instead of TRUNCATE:
        Some tables are referenced by foreign keys, so TRUNCATE may fail even
        when child tables are empty.
    """
    print(f"Deleting existing rows from table '{table_name}'...")
    with engine.begin() as conn:
        conn.execute(text(f"DELETE FROM {table_name}"))


def load_table(table_name: str, replace_existing: bool = False) -> None:
    """
    Load a selected CSV file into the target MySQL table.

    Args:
        table_name:
            MySQL table name to load.
        replace_existing:
            If True, delete existing rows from the target table before loading.
    """
    engine = get_engine()
    df = read_csv_for_table(table_name)

    # Convert pandas missing values to Python None for MySQL inserts
    df = df.where(pd.notnull(df), None)

    before_count = get_row_count(engine, table_name)
    print(f"Rows currently in '{table_name}': {before_count}")

    if replace_existing:
        delete_table_rows(engine, table_name)
        after_delete_count = get_row_count(engine, table_name)
        print(f"Rows after delete in '{table_name}': {after_delete_count}")

    print(f"Loading data into table '{table_name}'...")

    insert_method = None if table_name == "reviews" else "multi"
    chunk_size = 200 if table_name == "reviews" else 1000

    try:
        df.to_sql(
            name=table_name,
            con=engine,
            if_exists="append",
            index=False,
            chunksize=chunk_size,
            method=insert_method,
        )
    except Exception as e:
        print(f"Error while loading table '{table_name}': {e}")
        raise

    after_count = get_row_count(engine, table_name)
    print(f"Rows after load in '{table_name}': {after_count}")

    if after_count == len(df):
        print("Load completed successfully and row count matches the CSV.")
    else:
        print("Warning: row count does not match CSV row count.")
        print(f"CSV rows: {len(df)} | Table rows after load: {after_count}")


def print_usage() -> None:
    """Print script usage instructions."""
    print("Usage:")
    print("  python3 python/load_to_mysql.py <table_name> [--replace]")
    print()
    print("Example:")
    print("  python3 python/load_to_mysql.py sellers --replace")
    print()
    print("Supported table names:")
    for key in TABLE_FILE_MAP:
        print(f"  - {key}")


def main() -> None:
    """Parse arguments and run the selected table load."""
    if len(sys.argv) < 2:
        print_usage()
        sys.exit(1)

    table_name = sys.argv[1]
    replace_existing = "--replace" in sys.argv[2:]

    if table_name not in TABLE_FILE_MAP:
        print(f"Error: unsupported table '{table_name}'.")
        print_usage()
        sys.exit(1)

    load_table(table_name=table_name, replace_existing=replace_existing)


if __name__ == "__main__":
    main()