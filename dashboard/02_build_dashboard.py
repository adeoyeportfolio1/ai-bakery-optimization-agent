# ============================================================
# STAGE 5 — THE MANAGER'S WINDOW
# Lab 5.2: Build 4-Visual Dashboard (HTML + SVG)
#
# Input:  dashboard/bakery_dashboard_data.csv
# Output: dashboard/bakery_dashboard.html
# ============================================================

import pandas as pd
from pathlib import Path

df = pd.read_csv("dashboard/bakery_dashboard_data.csv")
df["date"] = pd.to_datetime(df["date"])

# ---------- KPI totals ----------
total_baked = int(df["units_baked"].sum())
total_sold = int(df["units_sold"].sum())
total_wasted = int(df["units_wasted"].sum())
waste_pct = (total_wasted / total_baked * 100) if total_baked else 0.0
total_waste_cost = float(df["waste_cost"].sum())
total_stockouts = int(df["stockout"].sum())

gauge_color = "#dc3545" if waste_pct > 15 else "#198754"
gauge_width = min(300, int((waste_pct / 50.0) * 300))

# ---------- Visual 3: Waste Cost by Product ----------
per_product = (
    df.groupby("product")
    .agg(waste_cost=("waste_cost", "sum"), stockout=("stockout", "sum"))
    .sort_values("waste_cost", ascending=False)
)
max_cost = per_product["waste_cost"].max() or 1.0

bars = []
y = 24
for prod, row in per_product.iterrows():
    w = int((row["waste_cost"] / max_cost) * 260)
    bars.append(
        f'<text x="8" y="{y+14}" font-size="13" fill="#222">{prod}</text>'
        f'<rect x="140" y="{y}" width="{w}" height="18" fill="#c0392b" rx="3"/>'
        f'<text x="{146+w}" y="{y+14}" font-size="12" fill="#222">${row["waste_cost"]:,.2f}</text>'
    )
    y += 32
bar_svg = "\n".join(bars)

# ---------- Visual 2: Daily Actual vs AI Forecast Line ----------
daily = (
    df.groupby("date")
    .agg(actual=("units_sold", "sum"), predicted=("ai_predicted_sold", "sum"))
    .reset_index()
    .sort_values("date")
)

W, H = 520, 200
pad_l, pad_r, pad_t, pad_b = 40, 15, 15, 30
max_y = max(daily["actual"].max(), daily["predicted"].max(), 1)
n = len(daily)

def xy(idx, val):
    x = pad_l + (idx / max(n - 1, 1)) * (W - pad_l - pad_r)
    yv = H - pad_b - (val / max_y) * (H - pad_t - pad_b)
    return x, yv

actual_pts = [f"{xy(i, r.actual)[0]:.1f},{xy(i, r.actual)[1]:.1f}" for i, r in enumerate(daily.itertuples())]
pred_pts = [f"{xy(i, r.predicted)[0]:.1f},{xy(i, r.predicted)[1]:.1f}" for i, r in enumerate(daily.itertuples())]

line_svg = f"""
<svg width="{W}" height="{H}">
  <line x1="{pad_l}" y1="{H-pad_b}" x2="{W-pad_r}" y2="{H-pad_b}" stroke="#999"/>
  <line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{H-pad_b}" stroke="#999"/>
  <polyline fill="none" stroke="#0d6efd" stroke-width="2" points="{' '.join(actual_pts)}"/>
  <polyline fill="none" stroke="#fd7e14" stroke-width="2" stroke-dasharray="5,4" points="{' '.join(pred_pts)}"/>
  <text x="{pad_l}" y="12" font-size="11" fill="#0d6efd">— Actual Sold</text>
  <text x="{pad_l+95}" y="12" font-size="11" fill="#fd7e14">-- AI Predicted</text>
</svg>
"""

# ---------- Visual 4: Stockout Matrix (Product x Day of Week) ----------
days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
matrix = (
    df.pivot_table(index="product", columns="day_of_week", values="stockout", aggfunc="sum", fill_value=0)
    .reindex(columns=days, fill_value=0)
)
header_cells = "".join(f"<th>{d[:3]}</th>" for d in days)
matrix_rows = []
for prod, row in matrix.iterrows():
    cells = []
    for d in days:
        v = int(row[d])
        bg = "#f8d7da" if v > 0 else "#eef2f5"
        cells.append(f'<td style="background:{bg}; text-align:center;">{v}</td>')
    matrix_rows.append(f"<tr><td><b>{prod}</b></td>{''.join(cells)}</tr>")
matrix_html = f"""
<table border="1" cellspacing="0" cellpadding="5" style="border-collapse:collapse; width:100%; font-size:12px;">
  <tr><th>Product</th>{header_cells}</tr>
  {''.join(matrix_rows)}
</table>
"""

# ---------- Final HTML ----------
html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Crumb & Craft Bakery — Manager's Dashboard</title>
<style>
  body {{ font-family: Arial, sans-serif; background:#f5f6f8; margin:0; padding:24px; color:#222; }}
  .header {{ margin-bottom:20px; }}
  .kpi-strip {{ display:flex; gap:14px; flex-wrap:wrap; margin-bottom:20px; }}
  .kpi {{ background:#fff; border-left:4px solid #0d6efd; padding:12px 16px; border-radius:6px; box-shadow:0 1px 4px rgba(0,0,0,.08); min-width:150px; }}
  .kpi b {{ display:block; font-size:20px; }}
  .grid {{ display:grid; grid-template-columns:1fr 1fr; gap:20px; }}
  .card {{ background:#fff; border-radius:8px; padding:18px; box-shadow:0 1px 5px rgba(0,0,0,.08); }}
  .card h2 {{ margin:0 0 12px; font-size:16px; }}
</style>
</head>
<body>
  <div class="header">
    <h1>🥐 Crumb & Craft Bakery — Manager's Window</h1>
    <p>Stage 5 Dashboard | 90 days of sales: {df['date'].min().date()} to {df['date'].max().date()}</p>
  </div>

  <div class="kpi-strip">
    <div class="kpi">Total Baked<b>{total_baked:,}</b></div>
    <div class="kpi">Total Sold<b>{total_sold:,}</b></div>
    <div class="kpi">Units Wasted<b>{total_wasted:,}</b></div>
    <div class="kpi">Waste Cost<b>${total_waste_cost:,.2f}</b></div>
    <div class="kpi">Stockout Days<b>{total_stockouts}</b></div>
  </div>

  <div class="grid">
    <div class="card">
      <h2>1. Daily Waste % Gauge (Target &lt; 15%)</h2>
      <div style="font-size:32px; font-weight:bold; color:{gauge_color};">{waste_pct:.1f}%</div>
      <svg width="320" height="28">
        <rect x="0" y="4" width="300" height="20" fill="#e9ecef" rx="4"/>
        <rect x="0" y="4" width="{gauge_width}" height="20" fill="{gauge_color}" rx="4"/>
      </svg>
      <p style="font-size:12px; color:#666;">Target: 15% | Baseline: 24.9%</p>
    </div>

    <div class="card">
      <h2>2. Actual Sales vs AI Forecast</h2>
      {line_svg}
    </div>

    <div class="card">
      <h2>3. Waste Cost by Product ($)</h2>
      <svg width="460" height="{y+10}">
        {bar_svg}
      </svg>
    </div>

    <div class="card">
      <h2>4. Stockout Matrix (Product × Day)</h2>
      {matrix_html}
    </div>
  </div>
</body>
</html>
"""

Path("dashboard/bakery_dashboard.html").write_text(html, encoding="utf-8")
print("Generated dashboard/bakery_dashboard.html")
print(f"Waste %: {waste_pct:.1f}% | Waste Cost: ${total_waste_cost:,.2f} | Stockouts: {total_stockouts}")