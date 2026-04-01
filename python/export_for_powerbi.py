"""
export_for_powerbi.py

Purpose:
    Export reporting-ready MySQL views to CSV files for Power BI.

Why this file exists:
    Power BI will be built on Windows, while MySQL and project development are
    being done on Mac. This script creates a clean handoff by exporting the
    final reporting views to CSV files.

What this script does:
    - reads MySQL credentials from the local .env file
    - connects to the Olist MySQL database
    - queries selected reporting views
    - exports each view to a CSV file in data/exports/

How to use:
    Run from the project root:

        python3 python/export_for_powerbi.py
"""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL


PROJECT_ROOT = Path(__file__).resolve().parent.parent
EXPORT_DIR = PROJECT_ROOT / "data" / "exports"
ENV_PATH = PROJECT_ROOT / ".env"

load_dotenv(dotenv_path=ENV_PATH)

VIEW_FILE_MAP = {
    "vw_monthly_sales_summary": "monthly_sales_summary.csv",
    "vw_category_sales_summary": "category_sales_summary.csv",
    "vw_delivery_performance_summary": "delivery_performance_summary.csv",
    "vw_seller_performance_summary": "seller_performance_summary.csv",
    "vw_payment_summary": "payment_summary.csv",
    "vw_review_summary": "review_summary.csv",
    "vw_customer_regional_summary": "customer_regional_summary.csv",
}


def get_mysql_config() -> dict[str, str | int]:
    """Read MySQL connection settings from the local .env file."""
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


def export_views_to_csv() -> None:
    """Export all configured reporting views to CSV files."""
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    engine = get_engine()

    for view_name, file_name in VIEW_FILE_MAP.items():
        print(f"Exporting {view_name}...")
        query = f"SELECT * FROM {view_name}"
        df = pd.read_sql(query, engine)

        output_path = EXPORT_DIR / file_name
        df.to_csv(output_path, index=False)

        print(f"Saved: {output_path}")
        print(f"Rows exported: {len(df)}")
        print("-" * 50)


if __name__ == "__main__":
    export_views_to_csv()