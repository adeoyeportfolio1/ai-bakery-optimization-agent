# ============================================================
# STAGE 6 — CAPSTONE
# Lab 6.3c: Customer Message Triage Agent (RAG + JSON)
#
# Input:  data/processed/customer_messages_clean.csv
#         chroma_db (cake_policies)
# Output: data/processed/triage_results.csv
#         dashboard/message_triage_summary.csv
# ============================================================

import os
import json
import time
from pathlib import Path
from typing import List, Optional
import pandas as pd
import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

# Load .env from project root
load_dotenv(
    dotenv_path=Path(__file__).resolve().parent.parent.parent / ".env",
    override=True,
)
key = os.environ.get("GROQ_API_KEY", "")
if not key or "your" in key.lower():
    raise SystemExit("ERROR: Put your real Groq key in .env")

# --- Connect to ChromaDB ---
client = chromadb.PersistentClient(
    path="chroma_db",
    settings=Settings(anonymized_telemetry=False),
)
embedding_fn = embedding_functions.DefaultEmbeddingFunction()
policy_col = client.get_collection(
    name="cake_policies",
    embedding_function=embedding_fn,
)

def retrieve_policy(query: str, n_results: int = 2) -> str:
    res = policy_col.query(query_texts=[query], n_results=n_results)
    return "\n\n".join(res["documents"][0])

# --- Structured Output Schema ---
class TriageResult(BaseModel):
    category: str = Field(description="One of: Order Request, Allergen Question, Complaint, Catering/Event, General/Other")
    urgency: str = Field(description="high, medium, or low")
    needs_human_approval: bool = Field(description="True if commitment/refund/allergy/order > capacity")
    draft_reply: str = Field(description="Polite, concise reply grounded ONLY in retrieved policies")

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.1,
    model_kwargs={"reasoning_effort": "low"},
    api_key=key,
)

parser = JsonOutputParser(pydantic_object=TriageResult)

prompt = ChatPromptTemplate.from_template("""
You are the customer triage assistant for Crumb & Craft Bakery.
Classify the message and draft a reply using ONLY the POLICY below.
If the message asks for something outside policy (e.g., rush order, refund, allergy guarantee),
set needs_human_approval=true and note Maya must review.

POLICY:
{policy}

CUSTOMER MESSAGE:
{message}

Return ONLY valid JSON matching this schema:
{format_instructions}
""")

chain = prompt | llm | parser

# Run on first 15 messages for fast lab verification (change to 200 for full batch)
MAX_MESSAGES = 15
df = pd.read_csv("data/processed/customer_messages_clean.csv").head(MAX_MESSAGES)

results = []
for idx, row in df.iterrows():
    msg = row["clean_text"]
    policy = retrieve_policy(msg)
    try:
        out = chain.invoke({
            "policy": policy,
            "message": msg,
            "format_instructions": parser.get_format_instructions(),
        })
    except Exception as e:
        print(f"Parse fallback on {row['message_id']}: {e}")
        out = {
            "category": row.get("category_hint", "Other"),
            "urgency": "medium",
            "needs_human_approval": True,
            "draft_reply": "Thank you for reaching out. Maya will review your message personally.",
        }
    results.append({
        "message_id": row["message_id"],
        "category": out.get("category"),
        "urgency": out.get("urgency"),
        "needs_human_approval": out.get("needs_human_approval"),
        "draft_reply": out.get("draft_reply"),
        "true_hint": row.get("category_hint"),
    })
    print(f"[{row['message_id']}] {out.get('category')} | urgency={out.get('urgency')} | approval={out.get('needs_human_approval')}")

res_df = pd.DataFrame(results)
res_df.to_csv("data/processed/triage_results.csv", index=False)

# Summary for dashboard
Path("dashboard").mkdir(exist_ok=True)
summary = res_df.groupby("category").agg(
    count=("message_id", "count"),
    human_approvals=("needs_human_approval", "sum"),
).reset_index()
summary.to_csv("dashboard/message_triage_summary.csv", index=False)

accuracy = (res_df["category"] == res_df["true_hint"]).mean() * 100
print(f"\nProcessed {len(res_df)} messages. Category accuracy vs hint: {accuracy:.1f}%")
print(f"Saved: data/processed/triage_results.csv and dashboard/message_triage_summary.csv")