# Power BI Export Tables Guide — Olist E-Commerce Project

## Purpose

This file explains which datasets should be exported from MySQL/Python and used in Power BI.

The project is developed on Mac, while Power BI is used on Windows.  
For simplicity and reproducibility, the dashboard should use exported CSV files instead of a direct MySQL connection.

---

## Recommended export workflow

1. Create and validate SQL reporting views in MySQL.
2. Use the Python export script to export reporting views to CSV.
3. Save exported files in `data/exports/`.
4. Transfer those files from Mac to Windows.
5. Load the CSV files into Power BI Desktop.

---

## Export script

Run this from the project root:

```bash
python3 python/export_for_powerbi.py