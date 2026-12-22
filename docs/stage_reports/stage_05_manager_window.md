# Stage 5 — The Manager's Window
## BI Export, Dashboard & Data Storytelling

### Deliverables
- BI export: `src/etl/04_export_for_bi.py` → `dashboard/bakery_dashboard_data.csv` (450 rows, 18 columns).
- 4-visual HTML/SVG dashboard: `dashboard/02_build_dashboard.py` → `dashboard/bakery_dashboard.html`.
- Executive briefing: `docs/stage_reports/stage_05_data_story.md`.
- Optional Power BI: same CSV loadable into Power BI Desktop (Gauge, Forecast line chart, Waste bar, Stockout matrix).

### Verified Metrics
- Date range: `2024-09-01` to `2024-11-29` (90 days, 450 product-days).
- Overall waste %: **24.9%** (5,944 wasted units; **$6,573.80** waste cost).
- Stockouts: **81 product-days**; est. lost revenue **$2,389.61** (conservative 15% unmet demand).
- Combined monthly loss estimate: **$2,987.80/month**.
- Highest waste product: **Croissant ($1,961.30, 1,783 units)**.

### Dashboard Visuals
1. **Daily Waste % Gauge**: 24.9% in red (>15% target).
2. **Actual Sales vs AI Forecast**: rolling 7-day average adjusted for weather/weekend vs actual sold.
3. **Waste Cost by Product**: horizontal bar sorted descending.
4. **Stockout Matrix**: product × day-of-week heatmap.