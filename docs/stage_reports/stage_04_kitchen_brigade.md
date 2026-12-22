# Stage 4 — The Kitchen Brigade
## Multi-Agent LangGraph Workflow & Function Calling

### Architecture
- **Agent 1 — Data Analyst**: queries SQLite `bakery.db` via `query_sales_history(days=7)` tool — returns avg sold, avg baked, stockout days, authoritative `unit_cost`, `selling_price`, and weather distribution.
- **Agent 2 — Bake Planner**: retrieves bakery rules from ChromaDB (`oven capacity 200`, `croissant prep 24h`, `weekend +40%`, `rain -33%`) and drafts structured JSON matching the `BakePlan` Pydantic schema.
- **Agent 3 — Supervisor**: recalculates total units from items, enriches `unit_cost` from SQLite `products` table, calls `calculate_waste_cost` Python tool for exact math, rejects plans over 200 units or unknown products.
- **Human-in-the-Loop (Maya)**: LangGraph pauses at `human_checkpoint` with full JSON plan; accepts `yes/no`; rejects loop back to Planner.

### Verified Run Evidence
- Draft v1: **235 units** → Supervisor Calculator: **$14.05 (14 wasted units)** → **REJECTED**: `total_units (235) exceeds oven capacity (200)`.
- Draft v2 (after feedback loop): **200 units** → Calculator: **$1.80 (2 wasted units)** → **APPROVED**.
- Human approval: `yes` → `Approved: True`, `Final plan total_units: 200`.
- Verified human rejection loop (`no` → Planner revises → re-approved).

### Precision Engineering Fix
Initial LLM draft guessed `unit_cost = 0.0`. Fixed by pulling `products.unit_cost` via SQL and overriding draft costs inside Supervisor before invoking Calculator — guaranteeing exact dollar math.