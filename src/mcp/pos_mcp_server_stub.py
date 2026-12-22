# ============================================================
# STAGE 6 — THE GRAND OPENING
# Lab 6.2: MCP Server Stub for POS Integration
#
# Purpose: Zero-dependency conceptual stub showing how MCP tools
#          map to a POS system (Square/Toast/Clover) instead of CSVs.
# ============================================================

import json


# Simulated POS backend responses (replace with real POS SDK calls)
MOCK_POS_DB = {
    "sales": [
        {"date": "2024-11-29", "product": "Croissant", "baked": 75, "sold": 64},
        {"date": "2024-11-29", "product": "Bagel", "baked": 64, "sold": 49},
        {"date": "2024-11-29", "product": "Muffin", "baked": 52, "sold": 37},
    ],
    "inventory": [
        {"ingredient": "Butter", "unit": "kg", "on_hand": 12.5, "reorder_level": 5.0},
        {"ingredient": "Flour", "unit": "kg", "on_hand": 40.0, "reorder_level": 15.0},
    ],
    "catalog": [
        {"product": "Croissant", "unit_cost": 1.10, "selling_price": 3.50},
        {"product": "Bagel", "unit_cost": 0.70, "selling_price": 2.50},
        {"product": "Muffin", "unit_cost": 0.85, "selling_price": 2.75},
    ],
}


def get_sales(start_date: str, end_date: str) -> dict:
    """MCP tool: fetch sales records in date range."""
    rows = [r for r in MOCK_POS_DB["sales"] if start_date <= r["date"] <= end_date]
    return {"tool": "get_sales", "range": [start_date, end_date], "rows": rows}


def get_inventory() -> dict:
    """MCP tool: fetch current ingredient inventory."""
    return {"tool": "get_inventory", "items": MOCK_POS_DB["inventory"]}


def get_product_costs() -> dict:
    """MCP tool: fetch authoritative unit_cost and selling_price."""
    return {"tool": "get_product_costs", "products": MOCK_POS_DB["catalog"]}


def submit_bake_plan(plan: dict) -> dict:
    """MCP tool: write approved bake plan to POS (only after human approval)."""
    if not plan.get("human_approved"):
        return {"tool": "submit_bake_plan", "status": "BLOCKED", "reason": "Human approval required"}
    return {
        "tool": "submit_bake_plan",
        "status": "ACCEPTED",
        "date": plan.get("date"),
        "total_units": plan.get("total_units"),
    }


MCP_TOOL_REGISTRY = {
    "get_sales": get_sales,
    "get_inventory": get_inventory,
    "get_product_costs": get_product_costs,
    "submit_bake_plan": submit_bake_plan,
}


def call_mcp_tool(name: str, arguments: dict) -> dict:
    """Dispatcher mimicking an MCP tools/call request."""
    if name not in MCP_TOOL_REGISTRY:
        return {"error": f"Unknown MCP tool: {name}"}
    return MCP_TOOL_REGISTRY[name](**arguments)


if __name__ == "__main__":
    print("=== MCP Tools Available ===")
    for tool_name in MCP_TOOL_REGISTRY:
        print(f"  - {tool_name}")

    print("\n=== 1. Agent 1 calls get_sales ===")
    res_sales = call_mcp_tool("get_sales", {"start_date": "2024-11-29", "end_date": "2024-11-29"})
    print(json.dumps(res_sales, indent=2))

    print("\n=== 2. Agent 3 calls get_product_costs ===")
    res_costs = call_mcp_tool("get_product_costs", {})
    print(json.dumps(res_costs, indent=2))

    print("\n=== 3. Unapproved submit_bake_plan (must be BLOCKED) ===")
    res_blocked = call_mcp_tool(
        "submit_bake_plan",
        {"plan": {"date": "2026-12-23", "total_units": 200, "human_approved": False}},
    )
    print(json.dumps(res_blocked, indent=2))

    print("\n=== 4. Approved submit_bake_plan (must be ACCEPTED) ===")
    res_ok = call_mcp_tool(
        "submit_bake_plan",
        {"plan": {"date": "2026-12-23", "total_units": 200, "human_approved": True}},
    )
    print(json.dumps(res_ok, indent=2))