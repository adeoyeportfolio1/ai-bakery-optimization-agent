# ============================================================
# STAGE 1 — THE FOUNDATION
# Lab 1.2: Load raw CSVs into Pandas
#
# Input:  data/raw/sales_daily.csv, maya_notebook.csv, products_costs.csv
# Output: Printed inspection (shape, columns, head, info, missing)
#
# Purpose: Take the first breath. Load the data and see what's in it,
#          without any cleaning or transformation yet.
# ============================================================

import pandas as pd
import numpy as np

# --- Section 1: Load the three datasets ---

sales = pd.read_csv("data/raw/sales_daily.csv")
notebook = pd.read_csv("data/raw/maya_notebook.csv")
products = pd.read_csv("data/raw/products_costs.csv")

# --- Section 2: Inspect sales_daily.csv ---

print("=" * 60)
print("SALES DATASET")
print("=" * 60)

print(f"\nShape: {sales.shape}")
print(f"Columns: {sales.columns.tolist()}")
print(f"\nFirst 5 rows:")
print(sales.head())
print(f"\nData types and non-null counts:")
sales.info()
print(f"\nMissing values per column:")
print(sales.isnull().sum())

# --- Section 3: Inspect maya_notebook.csv ---

print("\n" + "=" * 60)
print("MAYA'S NOTEBOOK DATASET")
print("=" * 60)

print(f"\nShape: {notebook.shape}")
print(f"Columns: {notebook.columns.tolist()}")
print(f"\nFirst 5 rows:")
print(notebook.head())
print(f"\nSample of raw_date formats (the messiness):")
print(notebook["raw_date"].head(10).tolist())

# --- Section 4: Inspect products_costs.csv ---

print("\n" + "=" * 60)
print("PRODUCTS & COSTS DATASET")
print("=" * 60)

print(f"\nShape: {products.shape}")
print(f"Columns: {products.columns.tolist()}")
print(f"\nAll rows (small table):")
print(products)# placeholder