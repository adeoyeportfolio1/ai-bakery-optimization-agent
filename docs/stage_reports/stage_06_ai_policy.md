 Crumb & Craft Bakery — AI System Policy & Safety Handbook
Version: 1.0  
Effective Date: 2026-12-22  
System Owner: Maya (Crumb & Craft Bakery)  
Engineering / Maintainer: Portfolio Project (`ai-bakery-optimization-agent`)



1. Purpose
This policy governs the Crumb & Craft AI Bake Planning System ("the System"). It defines the boundaries of automation, safety guardrails, data privacy rules, and human accountability. The System is decision-support software; it never operates the bakery autonomously.



2. What the System CAN Do
- Query historical sales, weather, and product costs from SQLite (`bakery.db`).
- Retrieve bakery operational rules from the vector database (`chroma_db`).
- Draft daily bake plan recommendations in strict JSON matching the `BakePlan` schema.
- Calculate exact waste dollar costs using the verified Python `calculate_waste_cost` tool.
- Reject plans that violate hard constraints (total units > 200, unknown products).
- Present validated plans to Maya for explicit human approval.



3. What the System MUST NEVER Do
- Never finalize a bake plan without human approval. Every plan must pass the Supervisor check *and* receive Maya's `yes`.
- Never bake or output more than 200 total units in a single daily plan (hard oven capacity constraint).
- Never invent unit costs or prices. Costs must come from SQLite `products` table via the Supervisor enrichment step.
- Never give definitive medical advice on allergens without a disclaimer: *"Verify with the official recipe and consult a medical professional for severe allergies."*
- Never store, log, or transmit customer personal data (PII) such as names, phone numbers, addresses, or payment details.
- Never make pricing decisions. The System may report cost impacts; Maya sets menu prices.
- Never run fully autonomously without human-in-the-loop approval checkpoints.



4. Data Privacy & Security Rules
- API keys (`GROQ_API_KEY`) are stored in `.env`, excluded from Git via `.gitignore`, and never committed.
- The vector database (`chroma_db`) contains only operational bakery rules—no customer data.
- Synthetic sales data is anonymized; customer messages in the Capstone must be stripped of PII before processing.
- Databases (`bakery.db`, `chroma_db/`) and raw data (`data/raw/`) are regenerable and not tracked in Git.
- No customer data is sent to third-party LLM endpoints beyond anonymized queries required for triage.



5. Human-in-the-Loop Requirements
- Bake Plan Approval: LangGraph must pause at `human_checkpoint` and require explicit `yes/no` input from Maya.
- Rejection Loop: If Maya rejects a plan, the System must route back to the Bake Planner with her feedback and produce a revised plan (capped at 3 revisions before escalation).
- Audit Logging: Revision counts, Supervisor rejections, and human approvals are printed/logged for review.



6. Failure Modes & Escalation

| Failure Mode | System Response |
| : | : |
| LLM returns invalid JSON / parser error | Fallback to deterministic rule-based draft; log error |
| Draft total > 200 units | Supervisor rejects with exact waste cost and routes back to Planner |
| Unknown product in plan | Supervisor rejects immediately; Planner must use valid products table only |
| Missing or invalid API key | System exits with clear error message; never silently falls back to unapproved logic |
| Missing data in SQLite | Use 7-day average fallback; flag warning in plan `notes` |
| Revisions exceed 3 attempts | Escalate to Maya for manual override |



7. Policy Review & Accountability
- Policy reviewed quarterly or after any operational incident.
- Maya retains final decision authority over every bake plan and customer reply.
- This policy is part of the repository documentation and is version-controlled.