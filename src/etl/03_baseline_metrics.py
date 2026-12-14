# ============================================================
# STAGE 1 — THE FOUNDATION
# Lab 1.4: Baseline Metrics (The Proof of the Problem)
#
# Input:  data/processed/sales_clean.csv
#         docs/stage_reports/stage_01_foundation.md
#
# Output: docs/stage_reports/stage_01_baseline_metrics.md
#         Updated stage_01_foundation.md (TBDs replaced with real $)
# ============================================================

import os
import numpy as np
import pandas as pd

os.makedirs("docs/stage_reports", exist_ok=True)

# --- Load cleaned sales data ---
sales = pd.read_csv("data/processed/sales_clean.csv")

# --- 1. Calculate waste ---
sales["waste_units"] = sales["units_baked"] - sales["units_sold"]
sales["waste_cost"] = sales["waste_units"] * sales["cost"]

# --- 2. Flag stockouts (sold == baked means we ran out) ---
sales["stockout"] = sales["units_sold"] == sales["units_baked"]

# --- 3. Estimate lost revenue on stockout days ---
# Conservative proxy: assume 15% unmet demand when we sold out
sales["estimated_lost_revenue"] = np.where(
    sales["stockout"],
    sales["units_baked"] * 0.15 * sales["price"],
    0.0,
)

# --- 4. Aggregate KPIs ---
total_baked = int(sales["units_baked"].sum())
total_sold = int(sales["units_sold"].sum())
total_waste_units = int(sales["waste_units"].sum())
waste_pct = (total_waste_units / total_baked) * 100
total_waste_cost = float(sales["waste_cost"].sum())
stockout_days = int(sales["stockout"].sum())
total_lost_revenue = float(sales["estimated_lost_revenue"].sum())
days_covered = int(sales["date"].nunique())

# Normalize to 30-day month
monthly_waste = total_waste_cost / (days_covered / 30.0)
monthly_lost = total_lost_revenue / (days_covered / 30.0)
monthly_combined = monthly_waste + monthly_lost
daily_waste_cost = total_waste_cost / days_covered

# --- 5. Per-product breakdown ---
per_product = sales.groupby("product").agg(
    units_baked=("units_baked", "sum"),
    units_sold=("units_sold", "sum"),
    waste_units=("waste_units", "sum"),
    waste_cost=("waste_cost", "sum"),
    stockout_days=("stockout", "sum"),
)
per_product["waste_pct"] = (
    per_product["waste_units"] / per_product["units_baked"] * 100
).round(1)
per_product = per_product.sort_values("waste_cost", ascending=False)

# --- 6. Build Markdown report ---
lines = []
lines.append("# Stage 1 — Baseline Metrics Report (Proof of the Problem)\n")
lines.append(
    f"**Period analyzed:** {days_covered} days "
    f"({sales['date'].min()} to {sales['date'].max()})\n"
)
lines.append("## Executive Summary\n")
lines.append(f"- **Total units baked:** {total_baked:,}")
lines.append(f"- **Total units sold:** {total_sold:,}")
lines.append(f"- **Total units wasted:** {total_waste_units:,}")
lines.append(f"- **Overall waste %:** {waste_pct:.1f}%")
lines.append(f"- **Total waste cost ({days_covered} days):** ${total_waste_cost:,.2f}")
lines.append(
    f"- **Stockout product-days:** {stockout_days} (out of {len(sales)} product-days)"
)
lines.append(f"- **Estimated lost revenue ({days_covered} days):** ${total_lost_revenue:,.2f}")
lines.append(f"- **Estimated combined monthly loss:** ${monthly_combined:,.2f}/month\n")

lines.append("## Per-Product Breakdown\n")
lines.append(
    "| Product | Baked | Sold | Wasted | Waste % | Waste Cost ($) | Stockout Days |"
)
lines.append("| :--- | ---: | ---: | ---: | ---: | ---: | ---: |")
for prod, row in per_product.iterrows():
    lines.append(
        f"| {prod} | {int(row['units_baked']):,} | {int(row['units_sold']):,} | "
        f"{int(row['waste_units']):,} | {row['waste_pct']:.1f}% | "
        f"${row['waste_cost']:,.2f} | {int(row['stockout_days'])} |"
    )

lines.append("\n## Key Insights\n")
lines.append(
    "1. **Dual failure confirmed:** Money is lost to both over-baking (waste) "
    "and under-baking (stockouts)."
)
lines.append(
    f"2. **Highest waste cost:** {per_product.index[0]} wastes the most dollars "
    f"(${per_product.iloc[0]['waste_cost']:,.2f})."
)
lines.append(
    f"3. **Most stockouts:** {per_product['stockout_days'].idxmax()} ran out on "
    f"{int(per_product['stockout_days'].max())} product-days."
)
lines.append(
    "\n*Note: Lost revenue uses a conservative 15% unmet-demand estimate on "
    "stockout days because true unrecorded demand is unobserved.*\n"
)

report = "\n".join(lines)
with open("docs/stage_reports/stage_01_baseline_metrics.md", "w", encoding="utf-8") as f:
    f.write(report)

# --- 7. Auto-update the [TBD] placeholders in stage_01_foundation.md ---
foundation_path = "docs/stage_reports/stage_01_foundation.md"
if os.path.exists(foundation_path):
    with open(foundation_path, "r", encoding="utf-8") as f:
        text = f.read()

    text = text.replace(
        "$[TBD] per month", f"${monthly_combined:,.2f} per month", 1
    )
    text = text.replace(
        "costing $[TBD] monthly", f"costing ${monthly_waste:,.2f} monthly", 1
    )
    text = text.replace(
        "estimated $[TBD] monthly", f"estimated ${monthly_lost:,.2f} monthly", 1
    )
    text = text.replace(
        "[Lab 1.4]", f"${daily_waste_cost:,.2f}/day"
    )

    with open(foundation_path, "w", encoding="utf-8") as f:
        f.write(text)
    print("Updated [TBD] placeholders in stage_01_foundation.md")

# --- 8. Print console summary ---
print("\n=== BASELINE METRICS (90 DAYS) ===")
print(f"Total Baked:        {total_baked:,}")
print(f"Total Wasted:       {total_waste_units:,} ({waste_pct:.1f}%)")
print(f"Waste Cost:         ${total_waste_cost:,.2f}")
print(f"Stockout Days:      {stockout_days} / {len(sales)} product-days")
print(f"Est. Lost Revenue:  ${total_lost_revenue:,.2f}")
print(f"Monthly Waste Est.: ${monthly_waste:,.2f}/month")
print(f"Monthly Lost Est.:  ${monthly_lost:,.2f}/month")
print(f"Monthly Combined:   ${monthly_combined:,.2f}/month")
print("\nPer-Product Summary:")
print(per_product.round(2).to_string())
print("\nSaved report to: docs/stage_reports/stage_01_baseline_metrics.md")# placeholder
