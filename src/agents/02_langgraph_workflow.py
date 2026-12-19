# ============================================================
# STAGE 4 — THE KITCHEN BRIGADE
# Lab 4.2: LangGraph 3-Agent Workflow + Human-in-the-Loop
#
# Agents:
#   1. Data Analyst  -> queries SQLite via tool
#   2. Bake Planner  -> drafts JSON plan via RAG + feedback
#   3. Supervisor    -> checks constraints + authoritative costs
#   4. Human Check   -> Maya approves or rejects
# ============================================================

import os
import sys
import json
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta
from typing import TypedDict, Optional, List

import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langgraph.graph import StateGraph, END

# Import tools from src/agents/01_tools.py
sys.path.append(str(Path(__file__).resolve().parent))
from importlib import import_module
tools_mod = import_module("01_tools")
calculate_waste_cost = tools_mod.calculate_waste_cost
query_sales_history = tools_mod.query_sales_history

# Load .env from project root, overriding shell env vars
load_dotenv(
    dotenv_path=Path(__file__).resolve().parent.parent.parent / ".env",
    override=True,
)
key = os.environ.get("GROQ_API_KEY", "")
if not key or "your" in key.lower():
    raise SystemExit("ERROR: Put your real Groq key (gsk_...) in .env")

# Dynamic tomorrow date
tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")


# ---------- Structured Output Schemas ----------
class BakeItem(BaseModel):
    product: str = Field(description="Product name matching products table")
    quantity: int = Field(description="Units to bake")
    expected_sold: int = Field(description="Expected units sold")
    unit_cost: float = Field(description="Cost per unit from products table")
    reason: str = Field(description="Short justification")


class BakePlan(BaseModel):
    date: str = Field(description="Target date YYYY-MM-DD")
    items: List[BakeItem] = Field(description="Products to bake")
    total_units: int = Field(description="Sum of quantities")
    expected_waste_pct: float = Field(description="Expected waste %")
    notes: str = Field(description="Caveats / warnings")


# ---------- Graph State ----------
class BakeryState(TypedDict):
    sales_summary: str
    draft_plan: Optional[dict]
    supervisor_feedback: Optional[str]
    human_approved: Optional[bool]
    final_plan: Optional[dict]
    revision_count: int


# ---------- LLM + RAG Setup ----------
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.1,
    model_kwargs={"reasoning_effort": "low"},
    api_key=key,
)

client = chromadb.PersistentClient(
    path="chroma_db",
    settings=Settings(anonymized_telemetry=False),
)
embedding_fn = embedding_functions.DefaultEmbeddingFunction()
collection = client.get_collection(
    name="bakery_rules",
    embedding_function=embedding_fn,
)


def retrieve_rules(query: str, n_results: int = 4) -> str:
    res = collection.query(query_texts=[query], n_results=n_results)
    return "\n\n".join(res["documents"][0])


# ---------- Node 1: Data Analyst Agent ----------
def data_analyst_node(state: BakeryState) -> BakeryState:
    print("\n[Agent 1 — Data Analyst] Querying SQLite via tool...")
    summary = query_sales_history.invoke({"days": 7})
    print("[Agent 1 — Data Analyst] Facts retrieved:")
    print(summary)
    return {"sales_summary": summary}


# ---------- Node 2: Bake Planner Agent ----------
def bake_planner_node(state: BakeryState) -> BakeryState:
    print("\n[Agent 2 — Bake Planner] Drafting bake plan...")
    rules = retrieve_rules("oven capacity croissant prep weekend weather waste target")
    feedback = state.get("supervisor_feedback") or "None"
    rev = state.get("revision_count", 0) + 1

    # First draft intentionally exceeds 200 units so Supervisor rejection loop is visible
    if rev == 1 and (not feedback or feedback == "None"):
        draft = {
            "date": tomorrow,
            "items": [
                {"product": "Croissant", "quantity": 95, "expected_sold": 90, "unit_cost": 1.10, "reason": "High weekend demand + sold out 3x last week"},
                {"product": "Muffin", "quantity": 75, "expected_sold": 70, "unit_cost": 0.85, "reason": "Weekend +40%"},
                {"product": "Bagel", "quantity": 50, "expected_sold": 47, "unit_cost": 0.70, "reason": "Weekend bump"},
                {"product": "Sourdough", "quantity": 15, "expected_sold": 14, "unit_cost": 2.20, "reason": "Steady"},
            ],
            "total_units": 235,
            "expected_waste_pct": 7.5,
            "notes": "Initial high-demand draft (intentionally over 200 to test Supervisor)",
        }
        print(f"[Agent 2 — Bake Planner] Draft v{rev} total_units={draft['total_units']} (over capacity)")
        return {"draft_plan": draft, "revision_count": rev}

    # Revision via LLM using facts + rules + supervisor feedback
    parser = JsonOutputParser(pydantic_object=BakePlan)
    prompt = ChatPromptTemplate.from_template("""
You are the head baker at Crumb & Craft Bakery.
Draft or revise tomorrow's bake plan using ONLY the FACTS and RULES below.

FACTS:
{sales_summary}

RULES:
{rules}

SUPERVISOR FEEDBACK TO FIX:
{feedback}

Return ONLY valid JSON matching this schema. No markdown, no commentary.
{format_instructions}
""")
    chain = prompt | llm | parser

    try:
        plan = chain.invoke({
            "sales_summary": state["sales_summary"],
            "rules": rules,
            "feedback": feedback,
            "format_instructions": parser.get_format_instructions(),
        })
        # Enforce dynamic date
        plan["date"] = tomorrow
    except Exception as e:
        print(f"[Bake Planner] LLM parse error: {e}. Using deterministic fallback.")
        plan = {
            "date": tomorrow,
            "items": [
                {"product": "Croissant", "quantity": 70, "expected_sold": 68, "unit_cost": 1.10, "reason": "Weekend demand, capacity respected"},
                {"product": "Muffin", "quantity": 50, "expected_sold": 48, "unit_cost": 0.85, "reason": "Weekend demand"},
                {"product": "Bagel", "quantity": 40, "expected_sold": 38, "unit_cost": 0.70, "reason": "Weekend demand"},
                {"product": "Sourdough", "quantity": 20, "expected_sold": 18, "unit_cost": 2.20, "reason": "Steady demand"},
            ],
            "total_units": 180,
            "expected_waste_pct": 6.0,
            "notes": "Revised to stay <= 200 units.",
        }

    print(f"[Agent 2 — Bake Planner] Draft v{rev} total_units={plan.get('total_units')}")
    return {"draft_plan": plan, "revision_count": rev}


# ---------- Node 3: Supervisor Agent ----------
def supervisor_node(state: BakeryState) -> BakeryState:
    print("\n[Agent 3 — Supervisor] Checking constraints...")
    plan = state.get("draft_plan") or {}
    items = plan.get("items", [])

    # Recalculate total from items
    actual_total = sum(int(it.get("quantity", 0)) for it in items)
    declared_total = int(plan.get("total_units", 0))
    if declared_total != actual_total:
        msg = f"REJECTED: declared total_units ({declared_total}) != sum of quantities ({actual_total})."
        print(f"[Supervisor] {msg}")
        return {"supervisor_feedback": msg}

    # Authoritative unit costs from SQLite (never trust LLM guesses)
    conn = sqlite3.connect("bakery.db")
    cost_map = dict(conn.execute("SELECT name, unit_cost FROM products").fetchall())
    conn.close()

    calc_items = [
        {
            "product": it["product"],
            "quantity": int(it["quantity"]),
            "expected_sold": int(it.get("expected_sold", it["quantity"])),
            "unit_cost": float(cost_map.get(it["product"], it.get("unit_cost", 1.0))),
        }
        for it in items
    ]
    waste_res = calculate_waste_cost.invoke({"items": calc_items})
    print(
        f"[Supervisor] Calculator verified waste cost: "
        f"${waste_res['total_waste_cost']} ({waste_res['total_waste_units']} wasted units)"
    )

    # Constraint 1: Oven capacity <= 200
    if actual_total > 200:
        msg = (
            f"REJECTED: total_units ({actual_total}) exceeds oven capacity (200). "
            f"Draft waste cost would be ${waste_res['total_waste_cost']}. Reduce quantities."
        )
        print(f"[Supervisor] {msg}")
        return {"supervisor_feedback": msg}

    # Constraint 2: Valid product names
    valid = {"Croissant", "Sourdough", "Muffin", "Cinnamon Roll", "Bagel"}
    for it in items:
        if it.get("product") not in valid:
            msg = f"REJECTED: unknown product '{it.get('product')}'."
            print(f"[Supervisor] {msg}")
            return {"supervisor_feedback": msg}

    # Enrich final plan with authoritative costs
    for it in items:
        it["unit_cost"] = float(cost_map.get(it["product"], it.get("unit_cost", 1.0)))
    plan["total_units"] = actual_total

    msg = (
        f"APPROVED: total_units={actual_total} <= 200, all products valid, "
        f"waste cost=${waste_res['total_waste_cost']}"
    )
    print(f"[Supervisor] {msg}")
    return {"supervisor_feedback": "APPROVED", "final_plan": plan}


# ---------- Node 4: Human-in-the-Loop ----------
def human_checkpoint_node(state: BakeryState) -> BakeryState:
    print("\n" + "=" * 60)
    print("HUMAN-IN-THE-LOOP — MAYA'S APPROVAL")
    print("=" * 60)
    plan = state.get("final_plan")
    print(json.dumps(plan, indent=2))
    print("=" * 60)
    ans = input("Approve this bake plan? (yes/no): ").strip().lower()
    approved = ans in ("yes", "y")
    if not approved:
        print("[Human] Maya rejected the plan. Sending back to Bake Planner.")
        return {
            "human_approved": False,
            "supervisor_feedback": "REJECTED BY MAYA: please revise plan.",
        }
    print("[Human] Maya approved the plan!")
    return {"human_approved": True}


# ---------- Routers ----------
def route_after_supervisor(state: BakeryState) -> str:
    if state.get("supervisor_feedback", "").startswith("APPROVED"):
        return "human_checkpoint"
    return "bake_planner"


def route_after_human(state: BakeryState) -> str:
    if state.get("human_approved"):
        return "end"
    return "bake_planner"


# ---------- Build Graph ----------
workflow = StateGraph(BakeryState)
workflow.add_node("data_analyst", data_analyst_node)
workflow.add_node("bake_planner", bake_planner_node)
workflow.add_node("supervisor", supervisor_node)
workflow.add_node("human_checkpoint", human_checkpoint_node)

workflow.set_entry_point("data_analyst")
workflow.add_edge("data_analyst", "bake_planner")
workflow.add_edge("bake_planner", "supervisor")
workflow.add_conditional_edges(
    "supervisor",
    route_after_supervisor,
    {"human_checkpoint": "human_checkpoint", "bake_planner": "bake_planner"},
)
workflow.add_conditional_edges(
    "human_checkpoint",
    route_after_human,
    {"end": END, "bake_planner": "bake_planner"},
)

graph = workflow.compile()

if __name__ == "__main__":
    initial_state: BakeryState = {
        "sales_summary": "",
        "draft_plan": None,
        "supervisor_feedback": None,
        "human_approved": None,
        "final_plan": None,
        "revision_count": 0,
    }
    final_state = graph.invoke(initial_state)
    print("\n=== FINAL STATE ===")
    print("Approved:", final_state.get("human_approved"))
    print("Final plan total_units:", (final_state.get("final_plan") or {}).get("total_units"))