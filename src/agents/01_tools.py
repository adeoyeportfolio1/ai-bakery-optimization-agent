# ============================================================
# STAGE 4 — THE KITCHEN BRIGADE
# Lab 4.1: Tools for Agents (Calculator + SQLite Query)
# ============================================================

import sqlite3
from langchain_core.tools import tool


@tool
def calculate_waste_cost(items: list[dict]) -> dict:
    """
    Calculate exact waste cost from a list of bake items.
    Each item dict must have: product, quantity, expected_sold, unit_cost.
    Returns total_waste_cost, total_waste_units, and per-item breakdown.
    """
    total_cost = 0.0
    total_waste = 0
    breakdown = []

    for item in items:
        qty = int(item.get("quantity", 0))
        sold = int(item.get("expected_sold", 0))
        cost = float(item.get("unit_cost", 0.0))
        waste_units = max(0, qty - sold)
        line_cost = waste_units * cost

        total_waste += waste_units
        total_cost += line_cost
        breakdown.append({
            "product": item.get("product", "Unknown"),
            "waste_units": waste_units,
            "cost": round(line_cost, 2),
        })

    return {
        "total_waste_cost": round(total_cost, 2),
        "total_waste_units": total_waste,
        "breakdown": breakdown,
    }


@tool
def query_sales_history(days: int = 7) -> str:
    """
    Query bakery.db for recent sales facts: average units sold per product,
    stockout count (sold == baked), and weather breakdown for the last N days.
    Use this tool to get real historical numbers before planning.
    """
    conn = sqlite3.connect("bakery.db")
    cur = conn.cursor()

    # Get last N distinct dates in DB
    cur.execute(
        "SELECT DISTINCT date FROM sales ORDER BY date DESC LIMIT ?",
        (days,),
    )
    dates = [r[0] for r in cur.fetchall()]
    if not dates:
        conn.close()
        return "No sales data found."

    oldest = min(dates)
    newest = max(dates)

    # Averages per product over those dates
    cur.execute(
        """
        SELECT p.name,
               ROUND(AVG(s.units_sold), 1) AS avg_sold,
               ROUND(AVG(s.units_baked), 1) AS avg_baked,
               SUM(CASE WHEN s.units_sold = s.units_baked THEN 1 ELSE 0 END) AS stockout_days
        FROM sales s
        JOIN products p ON s.product_id = p.product_id
        WHERE s.date >= ?
        GROUP BY p.name
        ORDER BY avg_sold DESC
        """,
        (oldest,),
    )
    rows = cur.fetchall()

    # Weather counts
    cur.execute(
        """
        SELECT weather, COUNT(*) FROM sales
        WHERE date >= ? GROUP BY weather
        """,
        (oldest,),
    )
    weather_rows = cur.fetchall()

    conn.close()

    lines = [
        f"Sales history from {oldest} to {newest} ({len(dates)} days):",
    ]
    for name, avg_sold, avg_baked, stockouts in rows:
        lines.append(
            f"  - {name}: avg_sold={avg_sold}, avg_baked={avg_baked}, stockout_days={stockouts}"
        )
    lines.append("Weather distribution:")
    for w, c in weather_rows:
        lines.append(f"  - {w}: {c} product-days")

    return "\n".join(lines)