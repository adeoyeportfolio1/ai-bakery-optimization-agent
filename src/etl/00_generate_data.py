# ============================================================
# STAGE 1 — THE FOUNDATION
# Lab 1.2a: Generate synthetic raw data
#
# Output: data/raw/sales_daily.csv      (450 rows = 90 days x 5 products)
#         data/raw/maya_notebook.csv    (90 rows, messy date formats)
#         data/raw/products_costs.csv   (5 rows, clean reference table)
#
# Purpose: Create realistic data with deliberate messiness (missing weather,
#          inconsistent dates) so the cleaning lab (1.3) has work to do.
# ============================================================

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
from pathlib import Path

# Fixed seed so the data is reproducible — anyone who runs this gets identical output
np.random.seed(42)
random.seed(42)

# Ensure the output folder exists
Path("data/raw").mkdir(parents=True, exist_ok=True)

# --- Configuration ---
PRODUCTS = {
    "Croissant":     {"price": 3.50, "cost": 1.10, "base_demand": 60},
    "Sourdough":     {"price": 8.00, "cost": 2.20, "base_demand": 25},
    "Muffin":        {"price": 2.75, "cost": 0.85, "base_demand": 40},
    "Cinnamon Roll": {"price": 4.00, "cost": 1.30, "base_demand": 35},
    "Bagel":         {"price": 2.50, "cost": 0.70, "base_demand": 50},
}

WEATHER = ["Sunny", "Cloudy", "Rain", "Windy"]
WEATHER_MULTIPLIER = {"Sunny": 1.0, "Cloudy": 0.95, "Rain": 0.67, "Windy": 0.85}
WEEKEND_MULTIPLIER = 1.4

# --- Generate 90 days of sales data ---
start_date = datetime(2024, 9, 1)
rows = []

for day_offset in range(90):
    current_date = start_date + timedelta(days=day_offset)
    day_of_week = current_date.weekday()
    is_weekend = day_of_week >= 5

    weather = random.choice(WEATHER)
    if random.random() < 0.08:  # 8% missing for realism
        weather = np.nan

    has_event = random.random() < 0.15

    for product_name, config in PRODUCTS.items():
        demand = config["base_demand"]
        demand *= WEATHER_MULTIPLIER.get(weather, 1.0) if pd.notna(weather) else 1.0
        demand *= WEEKEND_MULTIPLIER if is_weekend else 1.0
        if has_event:
            demand *= 1.2
        demand = int(demand * np.random.normal(1.0, 0.15))
        demand = max(0, demand)

        # Maya's gut-feel bake quantity (always ~25% over base, sometimes wrong)
        units_baked = int(config["base_demand"] * 1.25)
        if random.random() < 0.3:
            units_baked = int(units_baked * random.uniform(0.8, 1.3))

        units_sold = min(demand, units_baked)

        rows.append({
            "date": current_date.strftime("%Y-%m-%d"),
            "product": product_name,
            "units_baked": units_baked,
            "units_sold": units_sold,
            "price": config["price"],
            "cost": config["cost"],
            "weather": weather,
            "local_event": "Yes" if has_event else "No",
        })

sales_df = pd.DataFrame(rows)
sales_df.to_csv("data/raw/sales_daily.csv", index=False)
print(f"sales_daily.csv: {len(sales_df)} rows, "
      f"{sales_df['weather'].isna().sum()} missing weather values")

# --- Generate Maya's messy notebook ---
messy_dates = [
    "9/1", "9/2", "Sept 3", "9/4/24", "09-05-2024", "9/6", "Sept 7", "9/8",
    "9/9/24", "09/10", "9-11", "Sept 12", "9/13/2024", "9/14", "Sept 15",
    "09-16-24", "9/17", "9/18", "Sept 19", "9/20/24", "09/21", "9-22",
    "Sept 23", "9/24", "9/25/24", "Sept 26", "09-27", "9/28", "Sept 29",
    "9/30", "10/1", "Oct 2", "10/3/24", "10-4", "Oct 5", "10/6",
    "10/7/24", "Oct 8", "10-9", "10/10", "Oct 11", "10/12/24", "10-13",
    "Oct 14", "10/15", "10/16/24", "Oct 17", "10-18", "10/19", "Oct 20",
    "10-21", "10/22", "Oct 23", "10/24/24", "Oct 25", "10-26", "10/27",
    "Oct 28", "10-29", "10/30", "10/31", "Nov 1", "11/2/24", "11-3",
    "Nov 4", "11/5", "Nov 6", "11-7", "11/8/24", "Nov 9", "11-10",
    "Nov 11", "11/12", "Nov 13/24", "11-14", "Nov 15", "11/16", "11-17",
    "Nov 18/24", "11/19", "Nov 20", "11-21", "Nov 22", "11/23/24",
    "Nov 24", "11-25", "Nov 26", "11/27", "Nov 28/24", "11-29",
]

notes = [
    "Baked 75 croissants. Sold out by 10. Should've baked more!",
    "Rain today - nobody came. Threw away 20 muffins. Sad.",
    "Farmers market nearby. Busy! Croissants gone by 9:30.",
    "Normal day. Baked 80 bagels, sold 55. Same old.",
    "Weekend rush! Should've doubled the cinnamon rolls.",
    "Gut said bake extra sourdough. Gut was wrong. 15 left over.",
    "Croissants sold out again. This is the 4th time this week.",
    "Rain + Monday = dead. Baked too much. Again.",
    "Event at the park. Busy but not crazy. Muffins did well.",
    "Tried baking less today. Ran out of croissants at 10:15.",
]

notebook_rows = [
    {
        "raw_date": messy_date,
        "note": random.choice(notes),
        "mood": random.choice(["optimistic", "frustrated", "neutral", "tired"]),
    }
    for messy_date in messy_dates
]

notebook_df = pd.DataFrame(notebook_rows)
notebook_df.to_csv("data/raw/maya_notebook.csv", index=False)
print(f"maya_notebook.csv: {len(notebook_df)} rows")

# --- Generate products_costs.csv ---
products_rows = [
    {
        "product_name": name,
        "selling_price": config["price"],
        "unit_cost": config["cost"],
        "allergens": "Gluten" + (", Dairy" if name != "Sourdough" else ""),
        "max_daily_capacity": 200,
        "prep_time_hours": 24 if name == "Croissant" else 2,
        "shelf_life_days": 1 if name in ["Croissant", "Muffin"] else 2,
    }
    for name, config in PRODUCTS.items()
]

products_df = pd.DataFrame(products_rows)
products_df.to_csv("data/raw/products_costs.csv", index=False)
print(f"products_costs.csv: {len(products_df)} rows")
print("All raw data generated in data/raw/")# placeholder