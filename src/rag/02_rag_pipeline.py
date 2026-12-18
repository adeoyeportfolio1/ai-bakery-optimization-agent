# ============================================================
# STAGE 3 — THE RECIPE BOOK
# Lab 3.2: LangChain RAG Pipeline over ChromaDB bakery rules
#
# Input:  chroma_db/ (10 bakery rules), .env (GROQ_API_KEY)
# Output: Console answers grounded ONLY in bakery rules
# ============================================================

import os
import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# 1. Load API key from .env
from pathlib import Path
load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent.parent / ".env", override=True)
key = os.environ.get("GROQ_API_KEY", "")
if not key or "your" in key.lower():
    raise SystemExit("ERROR: Put your real Groq key (gsk_...) in .env")

# 2. Connect to persistent ChromaDB
client = chromadb.PersistentClient(
    path="chroma_db",
    settings=Settings(anonymized_telemetry=False),
)
embedding_fn = embedding_functions.DefaultEmbeddingFunction()
collection = client.get_collection(
    name="bakery_rules",
    embedding_function=embedding_fn,
)

# 3. Retriever helper
def retrieve_rules(query: str, n_results: int = 3) -> str:
    results = collection.query(query_texts=[query], n_results=n_results)
    return "\n\n".join(results["documents"][0])

# 4. Initialize Groq LLM (temperature=0 for deterministic answers)
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.0,
    api_key=key,
)

# 5. Prompt template forcing grounding in retrieved rules
rag_prompt = ChatPromptTemplate.from_template("""
You are the head baker at Crumb & Craft Bakery.
Use ONLY the RULES below to answer the QUESTION.
If the rules do not contain the answer, say exactly: "I don't have that rule."

RULES:
{rules}

QUESTION: {question}

ANSWER:
""")

# 6. Chain: retrieve -> prompt -> LLM -> string
rag_chain = (
    {
        "rules": lambda x: retrieve_rules(x["question"]),
        "question": lambda x: x["question"],
    }
    | rag_prompt
    | llm
    | StrOutputParser()
)

# 7. Test questions
questions = [
    "How long does croissant dough need to rest?",
    "What is the maximum number of items I can bake in a day?",
    "What should I do about baking when it rains?",
]

for q in questions:
    answer = rag_chain.invoke({"question": q})
    print(f"\nQ: {q}")
    print(f"A: {answer.strip()}")