# Stage 6 — The Grand Opening (Capstone)
## Customer Message Triage Agent — Solving the 26-Hour Reply Problem

### Business Problem
Maya spends **26 hours/week** manually replying to custom cake inquiries and her Google rating is slipping due to slow replies.

### Pipeline Built
1. **ETL + PII Cleaning** (`src/capstone/01_generate_and_clean_messages.py`): generated **200 synthetic customer messages** across 5 categories; regex stripped emails, phones, names before AI processing.
2. **Cake Policy RAG** (`src/capstone/02_build_cake_rag.py`): embedded **8 operational cake rules** (72h lead time, 50% deposit, base pricing, allergen policy, flavors/sizes, 15 orders/week cap, cancellation, pickup/delivery) into ChromaDB collection `cake_policies`.
3. **Triage Agent** (`src/capstone/03_message_triage_agent.py`): retrieves relevant policy via RAG, uses `ChatGroq` (`openai/gpt-oss-120b`, low reasoning effort) + Pydantic structured output `TriageResult` with fields `category`, `urgency`, `needs_human_approval`, `draft_reply`.

### Verified Run Results
- Processed 15-message lab batch: **80.0% category accuracy vs hint**.
- Human approval correctly triggered for complaints and severe allergen/guarantee inquiries.
- Policy grounding confirmed: deposit queries retrieved `50% non-refundable deposit` rule.
- `MAX_MESSAGES` in script can be set to `200` for full batch.

### ROI & Time Saved
- Manual triage: 26 hrs/week. Automated classification + draft replies removes reading/sorting and drafting overhead — estimated **70-80% time reduction (~18-20 hrs/week saved)**.
- Safety preserved: PII never leaves local preprocessing; sensitive cases route to Maya per AI Policy (`docs/stage_reports/stage_06_ai_policy.md`).

### Lessons Learned
- RAG collections must be built before agent scripts run (`InvalidCollectionException` when skipped).
- Grounding replies in policy + human approval flags prevents unauthorized commitments on allergens/refunds/rush orders.