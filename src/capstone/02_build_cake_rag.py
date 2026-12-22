# ============================================================
# STAGE 6 — CAPSTONE
# Lab 6.3b: Build ChromaDB collection 'cake_policies'
# ============================================================

import shutil
from pathlib import Path
import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions

policy_path = Path("data/raw/cake_policies.txt")
text = policy_path.read_text(encoding="utf-8")
policies = [p.strip() for p in text.split("\n\n") if p.strip()]

client = chromadb.PersistentClient(
    path="chroma_db",
    settings=Settings(anonymized_telemetry=False),
)
embedding_fn = embedding_functions.DefaultEmbeddingFunction()

# Delete collection if it already exists, then recreate cleanly
try:
    client.delete_collection("cake_policies")
except Exception:
    pass

collection = client.create_collection(
    name="cake_policies",
    embedding_function=embedding_fn,
)

for idx, pol in enumerate(policies):
    collection.add(documents=[pol], ids=[f"cake_policy_{idx:02d}"])

print(f"Stored {len(policies)} cake policy rules in collection 'cake_policies'")

# Quick test query
res = collection.query(query_texts=["How much deposit is needed for a custom cake?"], n_results=1)
print("Top match:", res["documents"][0][0][:120], "...")