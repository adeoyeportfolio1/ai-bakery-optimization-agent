# ============================================================
# STAGE 3 — THE RECIPE BOOK
# Lab 3.3: Structured JSON Bake Plan (Pydantic + LangChain)
# ============================================================

import os
import json
from pathlib import Path
from typing import List
import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

# Load .env explicitly from project root, forcing override of any shell vars
load_dotenv(
    dotenv_path=Path(__file__).resolve().parent.parent.parent / ".env",
    override=True,
)
key = os.environ.get("GROQ_API_KEY", "")
if not key or "your" in key.lower():
    raise SystemExit("ERROR: Put your real Groq key (gsk_...) in .env")


class BakeItem(BaseModel):
    product: str = Field(description="Product name matching products table")
    quantity: int = Field(description="Units to bake tomorrow")
    reason: str = Field(description="Short justification using weather/weekend rules")


class BakePlan(BaseModel):
    date: str = Field(description="Target date YYYY-MM-DD")
    items: List[BakeItem] = Field(description="Products and quantities")
    total_units: int = Field(description="Sum of quantities")
    expected_waste_pct: float = Field(description="Expected waste percentage")
    notes: str = Field(description="Any constraint warnings or caveats")


client = chromadb.PersistentClient(
    path="chroma_db",
    settings=Settings(anonymized_telemetry=False),
)
embedding_fn = embedding_functions.DefaultEmbeddingFunction()
collection = client.get_collection(
    name="bakery_rules",
    embedding_function=embedding_fn,
)


def retrieve_rules(query: str, n_results: int = 5) -> str:
    results = collection.query(query_texts=[query], n_results=n_results)
    return "\n\n".join(results["documents"][0])


# THIS IS THE BLOCK THAT WAS ACCIDENTALLY DELETED:
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.1,
    reasoning_effort="low",
    api_key=key,
)

parser = JsonOutputParser(pydantic_object=BakePlan)

prompt = ChatPromptTemplate.from_template("""
You are the head baker at Crumb & Craft Bakery.
Draft tomorrow's bake plan from the facts and rules.

FACTS:
{sales_summary}

BAKERY RULES:
{rules}

Return ONLY valid JSON matching this schema. No markdown fences, no commentary:
{format_instructions}
""")

chain = (
    {
        "sales_summary": lambda x: x["sales_summary"],
        "rules": lambda x: retrieve_rules("oven capacity weekend weather croissant prep"),
        "format_instructions": lambda x: parser.get_format_instructions(),
    }
    | prompt
    | llm
    | parser
)

sales_summary = """
Last 7-day averages:
Croissant=70, Sourdough=25, Muffin=45, Cinnamon Roll=35, Bagel=55.
Tomorrow is Saturday. Weather: Sunny. No local events.
Croissants sold out 3 times last week.
"""

plan = chain.invoke({"sales_summary": sales_summary})
print(json.dumps(plan, indent=2))

sum_check = sum(item["quantity"] for item in plan["items"])
print(f"\n[Check] Sum of item quantities = {sum_check}")
if sum_check > 200:
    print("[ALERT] Plan exceeds 200-unit oven capacity — Stage 4 Supervisor will reject this.")