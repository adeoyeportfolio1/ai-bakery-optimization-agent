# ============================================================
# STAGE 2 — THE WALK-IN COOLER
# Lab 2.3: Build ChromaDB Vector Store with Bakery Rules
#
# Input:  data/raw/bakery_rules.txt
# Output: chroma_db/ (persistent vector database)
# ============================================================

import shutil
from pathlib import Path
import chromadb
from chromadb.utils import embedding_functions

# Clean rebuild so you don't duplicate rules on re-runs
if Path("chroma_db").exists():
    shutil.rmtree("chroma_db")
    print("Removed old chroma_db for clean rebuild")

# --- 1. Persistent client ---
client = chromadb.PersistentClient(path="chroma_db")

# --- 2. Free local embedding model (all-MiniLM-L6-v2) ---
embedding_fn = embedding_functions.DefaultEmbeddingFunction()

# --- 3. Collection (like a table, but for vectors) ---
collection = client.get_or_create_collection(
    name="bakery_rules",
    embedding_function=embedding_fn,
)

# --- 4. Load rules and split by paragraph ---
raw_text = Path("data/raw/bakery_rules.txt").read_text(encoding="utf-8")
rules = [r.strip() for r in raw_text.split("\n\n") if r.strip()]
print(f"Loaded {len(rules)} rules")

# --- 5. Store each rule with a unique ID ---
for idx, rule in enumerate(rules):
    collection.add(
        documents=[rule],
        ids=[f"rule_{idx:02d}"],
    )
print(f"Stored {len(rules)} rules in ChromaDB collection 'bakery_rules'")

# --- 6. Semantic search test ---
queries = [
    "How long does croissant dough need to rest?",
    "What happens to sales when it rains?",
    "What is the maximum oven capacity?",
]

for q in queries:
    results = collection.query(query_texts=[q], n_results=2)
    print(f"\nQUERY: {q}")
    for rank, doc in enumerate(results["documents"][0], start=1):
        print(f"  {rank}. {doc[:110]}...")# placeholder

from chromadb.config import Settings
client = chromadb.PersistentClient(
    path="chroma_db",
    settings=Settings(anonymized_telemetry=False),
)