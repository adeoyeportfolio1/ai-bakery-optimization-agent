# 🥐 The Bakery Intelligence Lab: From Gut-Feel to AI Solutions Architect

> **A hands-on, stage-by-stage transformation of a struggling bakery into a data-driven, multi-agent AI operation.**

## 📉 The Business Problem
**Crumb & Craft Bakery** is bleeding money. Owner Maya relies on gut-feel decisions, resulting in a **24.9% daily waste rate** (**$6,573.80 lost over 90 days**) while simultaneously losing revenue on best-sellers (croissants sell out early on multiple days).

Secondary problem: Maya spends **26 hours/week** manually replying to custom cake messages, and her Google rating is slipping.

## 🎯 The Objective
Build a production-ready, multi-agent AI system that:
1. **Predicts demand** using historical data, weather, and local events.
2. **Generates bake plans** via a LangGraph multi-agent workflow (Data Analyst, Bake Planner, Supervisor).
3. **Enforces constraints** (oven capacity ≤200, valid products, authoritative SQLite costs) before Maya sees the plan.
4. **Deploys a RAG pipeline** to triage customer messages and draft policy-grounded replies.

---

## 🧠 The Methodology
This is a structured renovation using the 6-stage AI Solutions Architect framework, with root cause traced via **5 Whys** and **Fishbone Diagrams**, and a full lab journal committed stage by stage.

| Stage | Role | Business Deliverable | Tech Stack |
| :--- | :--- | :--- | :--- |
| **1. Detective** | Problem Analysis & ETL | Cleaned CSVs + Baseline Metrics (**24.9% waste, $6,573.80 lost**) | Python, Pandas |
| **2. Architect** | Database & RAG | SQLite `bakery.db` (450 sales, 369 waste) + ChromaDB `bakery_rules` | SQLite, ChromaDB |
| **3. Draftsman** | Prompt & RAG | LangChain RAG + structured JSON `BakePlan` | LangChain, Groq |
| **4. Builder** | Agents & Workflow | LangGraph 3-agent loop + Calculator tool + Human-in-the-Loop | LangGraph, Pydantic |
| **5. Inspector** | Dashboard & Story | 4-visual HTML/SVG dashboard + Morning Briefing | Python SVG, HTML/CSS |
| **6. Owner** | Policy, MCP & Capstone | AI Policy, MCP POS stub, Customer Message Triage Agent (80% accuracy) | MCP concept, RAG |

---

## 🏗️ System Architecture (LangGraph Workflow)

1. **Agent 1 — Data Analyst**: Queries SQLite for historical sales, stockouts, weather, and authoritative costs.
2. **Agent 2 — Bake Planner**: Retrieves bakery rules via RAG, drafts JSON plan.
3. **Agent 3 — Supervisor**: Enforces `total_units <= 200`, validates products, computes exact waste cost via Python Calculator tool. Rejects and loops back to Planner on violation (Draft v1 235 units / $14.05 waste rejected → revised to 200 units / $1.80 approved).
4. **Human-in-the-Loop**: Maya reviews validated JSON plan and approves/rejects.

---

## 📂 Repository Structure

```text
ai-bakery-optimization-agent/
├── data/                   # Raw (messy) and Processed (cleaned) CSVs
├── docs/
│   └── stage_reports/      # Full lab journal
│       ├── stage_01_foundation.md
│       ├── stage_01_baseline_metrics.md
│       ├── stage_04_kitchen_brigade.md
│       ├── stage_05_data_story.md
│       ├── stage_05_manager_window.md
│       ├── stage_06_ai_policy.md
│       ├── stage_06_mcp_architecture.md
│       └── stage_06_capstone_report.md
├── src/
│   ├── etl/                # 00_generate_data, 01_load, 02_clean, 03_baseline, 04_export_for_bi
│   ├── database/           # schema.sql, 01_ingest_sqlite.py
│   ├── rag/                # 01_build_vector_store, 02_rag_pipeline, 03_structured_bake_plan
│   ├── agents/             # 01_tools, 02_langgraph_workflow
│   ├── capstone/           # 01_generate_clean_messages, 02_build_cake_rag, 03_message_triage_agent
│   ├── mcp/                # pos_mcp_server_stub.py
│   └── utils/
├── dashboard/              # bakery_dashboard_data.csv, bakery_dashboard.html, message_triage_summary.csv
├── requirements.txt
└── .env.example
## Live Interactive Dashboard

Open the Crumb & Craft Manager Window: https://myportfolio19.github.io/ai-bakery-optimization-agent/dashboard/bakery_dashboard.html

The dashboard shows: Daily Waste % Gauge (24.9% vs 15% target), Actual Sales vs AI Forecast line chart, Waste Cost by Product bar chart, and Stockout Matrix.


## Live Interactive Dashboard

Open the Crumb & Craft Manager Window: https://myportfolio19.github.io/ai-bakery-optimization-agent/dashboard/bakery_dashboard.html

The dashboard shows: Daily Waste % Gauge, Actual Sales vs AI Forecast line chart, Waste Cost by Product bar chart, and Stockout Matrix.

