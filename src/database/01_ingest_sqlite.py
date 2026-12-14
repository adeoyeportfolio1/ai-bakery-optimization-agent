# ============================================================
# STAGE 2 — THE WALK-IN COOLER
# Lab 2.2: Load cleaned CSVs into SQLite (bakery.db)
#
# Input:  data/processed/products_clean.csv
#         data/processed/sales_clean.csv
#         src/database/schema.sql
#
# Output: bakery.db (SQLite database)
# ============================================================

import sqlite3
from pathlib import Path
import pandas as pd

DB_PATH = "bakery.db"

# If rebuilding from scratch, remove old DB so schema runs cleanly
if Path(DB_PATH).exists():
    Path(DB_PATH).unlink()
    print("Removed existing bakery.db for a clean rebuild")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# --- 1. Apply SQL schema ---
schema_sql = Path("src/database/schema.sql").read_text(encoding="utf-8")
cursor.executescript(schema_sql)
conn.commit()
print("Tables created from schema.sql")

# --- 2. Insert products ---
products_df = pd.read_csv("data/processed/products_clean.csv")

for _, row in products_df.iterrows():
    cursor.execute(
        """
        INSERT OR IGNORE INTO products
        (name, selling_price, unit_cost, allergens,
         max_daily_capacity, prep_time_hours, shelf_life_days)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            row["product_name"],
            float(row["selling_price"]),
            float(row["unit_cost"]),
            row["allergens"],
            int(row["max_daily_capacity"]),
            int(row["prep_time_hours"]),
            int(row["shelf_life_days"]),
        ),
    )
conn.commit()
print(f"Inserted {len(products_df)} products")

# Build name -> product_id lookup map
product_map = dict(
    cursor.execute("SELECT name, product_id FROM products").fetchall()
)

# --- 3. Insert sales ---
sales_df = pd.read_csv("data/processed/sales_clean.csv")

for _, row in sales_df.iterrows():
    cursor.execute(
        """
        INSERT INTO sales
        (date, product_id, units_baked, units_sold, weather, local_event)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            str(row["date"])[:10],
            product_map[row["product"]],
            int(row["units_baked"]),
            int(row["units_sold"]),
            row["weather"],
            row["local_event"],
        ),
    )
conn.commit()
print(f"Inserted {len(sales_df)} sales rows")

# --- 4. Insert waste (derived from sales) ---
waste_count = 0
for _, row in sales_df.iterrows():
    wasted = int(row["units_baked"]) - int(row["units_sold"])
    if wasted > 0:
        cursor.execute(
            """
            INSERT INTO waste (date, product_id, units_wasted, cost_lost)
            VALUES (?, ?, ?, ?)
            """,
            (
                str(row["date"])[:10],
                product_map[row["product"]],
                wasted,
                wasted * float(row["cost"]),
            ),
        )
        waste_count += 1
conn.commit()
print(f"Inserted {waste_count} waste rows")

# --- 5. Verify with SQL JOIN ---
print("\n--- Verification: Totals by Product (SQL JOIN) ---")
cursor.execute(
    """
    SELECT p.name,
           SUM(s.units_baked) AS total_baked,
           SUM(s.units_sold)  AS total_sold,
           ROUND(SUM(s.units_baked - s.units_sold) * 100.0 / SUM(s.units_baked), 1) AS waste_pct
    FROM sales s
    JOIN products p ON s.product_id = p.product_id
    GROUP BY p.name
    ORDER BY waste_pct DESC
    """
)
for row in cursor.fetchall():
    print(f"  {row[0]:<15} baked={row[1]:<6} sold={row[2]:<6} waste={row[3]:>5}%")

conn.close()
print("\nSaved SQLite database to bakery.db")# placeholder
