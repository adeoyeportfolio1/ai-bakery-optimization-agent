# ============================================================
# STAGE 5 — THE MANAGER'S WINDOW
# Lab 5.1: Export SQLite data to flat CSV for Power BI
#
# Input:  bakery.db
# Output: dashboard/bakery_dashboard_data.csv
# ============================================================

import os
import sqlite3
import pandas as pd
import numpy as np

os.makedirs("dashboard", exist_ok=True)
conn = sqlite3.connect("bakery.db")

query = """
SELECT
    s.date,
    p.name AS product,
    p.selling_price,
    p.unit_cost,
    s.units_baked,
    s.units_sold,
    (s.units_baked - s.units_sold) AS units_wasted,
    ROUND((s.units_baked - s.units_sold) * p.unit_cost, 2) AS waste_cost,
    ROUND(s.units_sold * p.selling_price, 2) AS revenue,
    s.weather,
    s.local_event,
    CASE WHEN s.units_sold = s.units_baked THEN 1 ELSE 0 END AS stockout
FROM sales s
JOIN products p ON s.product_id = p.product_id
ORDER BY s.date, p.name
"""

df = pd.read_sql_query(query, conn)
conn.close()

df["date"] = pd.to_datetime(df["date"])
df["day_of_week"] = df["date"].dt.day_name()
df["week"] = df["date"].dt.isocalendar().week
df["is_weekend"] = df["day_of_week"].isin(["Saturday", "Sunday"]).astype(int)
df["waste_pct"] = np.where(
    df["units_baked"] > 0,
    (df["units_wasted"] / df["units_baked"] * 100).round(1),
    0.0,
)

# Baseline AI forecast proxy: 7-day rolling average sales per product,
# adjusted by simple weather multiplier + weekend multiplier from rules.
df = df.sort_values(["product", "date"])
df["rolling_7d_sold"] = (
    df.groupby("product")["units_sold"]
    .transform(lambda s: s.shift(1).rolling(7, min_periods=1).mean())
    .round(1)
)
weather_mult = df["weather"].map({"Sunny": 1.0, "Cloudy": 0.95, "Rain": 0.67, "Windy": 0.85}).fillna(0.9)
weekend_mult = df["is_weekend"].map({1: 1.4, 0: 1.0})
df["ai_predicted_sold"] = (df["rolling_7d_sold"] * weather_mult * weekend_mult).round(1)

df.to_csv("dashboard/bakery_dashboard_data.csv", index=False)
print(f"Exported {len(df)} rows to dashboard/bakery_dashboard_data.csv")
print("Columns:", df.columns.tolist())
print(f"Date range: {df['date'].min().date()} to {df['date'].max().date()}")
print(f"Overall waste %: {(df['units_wasted'].sum() / df['units_baked'].sum() * 100):.1f}%")