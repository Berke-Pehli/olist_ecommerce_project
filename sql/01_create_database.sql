/*
Purpose:
    Create the main MySQL database for the Olist e-commerce project.

Why this file exists:
    This project uses MySQL as the central relational database for storing,
    querying, and validating the Olist dataset before analysis in Python
    and reporting in Power BI.

Notes:
    - The database is created only if it does not already exist.
    - The USE statement ensures later table-creation scripts run in the
      correct database.
*/

CREATE DATABASE IF NOT EXISTS olist_ecommerce;

USE olist_ecommerce;