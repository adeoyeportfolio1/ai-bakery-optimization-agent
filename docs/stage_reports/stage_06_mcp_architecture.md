 Stage 6 — MCP Architecture Mapping (POS Integration)

 Goal
Show how the Crumb & Craft AI agents connect to Maya's real Point-of-Sale (POS) system via a Model Context Protocol (MCP) Server instead of local CSVs/SQLite.

 Architecture

```text
┌────────────────────────┐       MCP (stdio / HTTP)       ┌────────────────────────┐       REST / SDK       ┌──────────────────┐
│  LangGraph Agents      │ ◄────────────────────────────► │  MCP Server            │ ◄────────────────────► │  Maya's POS      │
│  (Data Analyst,        │  tools/list, tools/call        │  (pos_mcp_server_stub) │  get_sales, inventory  │  (Square/Toast)  │
│   Bake Planner,        │                                │  Auth + Schema checks  │  submit_plan           └──────────────────┘
│   Supervisor)          │                                └────────────────────────┘
└────────────────────────┘