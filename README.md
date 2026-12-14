# 🥐 The Bakery Intelligence Lab: From Gut-Feel to AI Solutions Architect

> **A hands-on, stage-by-stage transformation of a struggling bakery into a data-driven, multi-agent AI operation.**

## 📉 The Business Problem
**Crumb & Craft Bakery** is bleeding money. Owner Maya relies on gut-feel decisions, resulting in a **22% daily waste rate** (approx. $5,800 lost over 90 days) while simultaneously losing revenue on best-sellers (croissants sell out by 10 AM four days a week). 

The secondary problem: Maya spends **26 hours/week** manually replying to custom cake inquiries, and her Google rating is slipping.

## 🎯 The Objective
Build a production-ready, multi-agent AI system that:
1. **Predicts demand** accurately using historical data, weather, and local events.
2. **Generates bake plans** via a LangGraph multi-agent workflow (Data Analyst, Bake Planner, Supervisor).
3. **Enforces constraints** (oven capacity, prep time) before Maya ever sees the plan.
4. **Deploys a RAG pipeline** to triage customer messages and draft replies (Capstone).

---

## 🧠 The Methodology: How We Solve This

This is not a tutorial. This is a **structured renovation** based on the 6-stage AI Solutions Architect framework. The root cause is traced using **5 Whys** and **Fishbone Diagrams**, and the solution is built using an advanced AI stack.

| Stage | Role | Business Deliverable | Tech Stack Deployed |
| :--- | :--- | :--- | :--- |
| **1. Detective** | Problem Analysis & ETL | Cleaned data + Baseline Metrics Report (proving the 22% waste) | Python, Pandas |
| **2. Architect** | Database Design & RAG | SQLite Database + ChromaDB Vector Store (Bakery Rules) | SQLite, ChromaDB |
| **3. Draftsman** | Prompt Engineering | LangChain RAG pipeline that retrieves rules and outputs JSON | LangChain, Groq |
| **4. Builder** | Agents & Workflows | LangGraph workflow with Human-in-the-Loop and Function Calling | LangGraph, Pydantic |
| **5. Inspector** | Dashboards | Power BI dashboard proving ROI + Data Story for Maya | Power BI, DAX |
| **6. Owner** | MCP & Deployment | Universal MCP connection to POS + AI Safety Policy | MCP, Python |

---

## 🏗️ System Architecture (The LangGraph Workflow)

The core of the solution is a **Quality Control Loop** that prevents bad decisions:

1. **Agent 1 (Data Analyst):** Queries SQLite for historical sales, weather, and stockouts.
2. **Agent 2 (Bake Planner):** Uses RAG to check bakery rules (e.g., *Croissants need 24hr prep*), then drafts a JSON bake plan.
3. **Agent 3 (Supervisor):** Checks the plan against hard constraints (e.g., *Oven capacity < 200 units*). If it fails, it loops back to Agent 2.
4. **Human-in-the-Loop:** Maya reviews the validated plan in a UI and clicks "Approve".

---

## 📂 Repository Structure

```text
ai-bakery-optimization-agent/
│
├── data/                   # Raw (messy) and Processed (cleaned) CSVs
├── docs/                   
│   └── stage_reports/      # The complete lab journal (auto-documented)
│       ├── stage_01_foundation.md
│       ├── stage_02_cooler.md
│       └── ...
├── src/                    # The Engine
│   ├── etl/                # Stage 1: Data cleaning and generation scripts
│   ├── database/           # Stage 2: SQL schema and ingestion
│   ├── rag/                # Stage 3: Vector store and RAG pipeline
│   └── agents/             # Stage 4: LangGraph multi-agent workflow
│
├── dashboard/              # Stage 5: Power BI files and export scripts
├── .env.example            # API keys template
└── requirements.txt        # Pinned dependencieS
