# ============================================================
# STAGE 1 — THE FOUNDATION
# Lab 1.3: Clean raw CSVs into processed data
#
# Input:  data/raw/sales_daily.csv
#         data/raw/maya_notebook.csv
#         data/raw/products_costs.csv
#
# Output: data/processed/sales_clean.csv
#         data/processed/notebook_clean.csv
#         data/processed/products_clean.csv
#
# Purpose: Fix missing weather values (forward-fill), standardize
#          Maya's messy dates to YYYY-MM-DD, and validate units.
# ============================================================

import os
from datetime import datetime
import pandas as pd
from dateutil import parser

# --- Ensure output directory exists ---
os.makedirs("data/processed", exist_ok=True)

# ============================================================
# 1. CLEAN SALES DATA
# ============================================================
sales = pd.read_csv("data/raw/sales_daily.csv")

print("=== SALES BEFORE CLEANING ===")
print(f"Rows: {len(sales)}")
print(f"Missing weather: {sales['weather'].isna().sum()}")

# Forward-fill missing weather: replace NaN with last known weather above it
sales["weather"] = sales["weather"].ffill()

# Convert date string to proper datetime object
sales["date"] = pd.to_datetime(sales["date"])

# Drop exact duplicate rows
sales = sales.drop_duplicates()

# Flag invalid rows (negative quantities are impossible)
sales["is_valid"] = (sales["units_baked"] >= 0) & (sales["units_sold"] >= 0)

print("\n=== SALES AFTER CLEANING ===")
print(f"Rows: {len(sales)}")
print(f"Missing weather: {sales['weather'].isna().sum()}")
print(f"Invalid rows: {(~sales['is_valid']).sum()}")

sales.to_csv("data/processed/sales_clean.csv", index=False)
print("Saved: data/processed/sales_clean.csv")

# ============================================================
# 2. CLEAN MAYA'S NOTEBOOK DATES
# ============================================================
notebook = pd.read_csv("data/raw/maya_notebook.csv")


def parse_messy_date(raw_date, reference_year=2024):
    """
    Parse inconsistent date strings ('9/1', 'Sept 3', '09-05-2024')
    into standard YYYY-MM-DD format.
    """
    try:
        parsed = parser.parse(str(raw_date), default=datetime(reference_year, 1, 1))
        return parsed.strftime("%Y-%m-%d")
    except (ValueError, TypeError):
        return None


notebook["clean_date"] = notebook["raw_date"].apply(parse_messy_date)

failed = notebook[notebook["clean_date"].isna()]
print("\n=== NOTEBOOK AFTER CLEANING ===")
print(f"Total rows: {len(notebook)}")
print(f"Failed to parse: {len(failed)}")
print("\nSample raw_date -> clean_date (first 10):")
print(notebook[["raw_date", "clean_date"]].head(10).to_string(index=False))

notebook.to_csv("data/processed/notebook_clean.csv", index=False)
print("\nSaved: data/processed/notebook_clean.csv")

# ============================================================
# 3. COPY CLEAN PRODUCTS TABLE
# ============================================================
products = pd.read_csv("data/raw/products_costs.csv")
products.to_csv("data/processed/products_clean.csv", index=False)
print(f"\nSaved: data/processed/products_clean.csv ({len(products)} rows)")# placeholder
