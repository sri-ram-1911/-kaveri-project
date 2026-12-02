"""Persistent semantic index over the supplied SQL data dictionary."""
from __future__ import annotations
import re
from pathlib import Path
from src.rag import ROOT, embed

DICTIONARY = ROOT / "data" / "raw" / "data_dictionary.md"
CHROMA_DIR = ROOT / ".indexes" / "chroma"
TOP_K, MAX_DISTANCE = 4, 1.6

def table_descriptions(path: str | Path = DICTIONARY) -> dict[str, str]:
    text = Path(path).read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r"^##\s+`?(\w+)`?\s*$(.*?)(?=^##\s|\Z)", text, re.M | re.S):
        name, body = m.group(1), m.group(2)
        cols = re.findall(r"^\|\s*`?(\w+)`?\s*\|\s*(.+?)\s*\|$", body, re.M)
        if cols and name not in out:
            out[name] = f"Table {name}. Columns: " + "; ".join(f"{c}: {d}" for c, d in cols)
    if not out:
        raise ValueError(f"No table definitions found in {path}")
    return out

class _Embedder:
    def __call__(self, input):
        return embed(list(input)).tolist()
    def name(self): return "minilm"
    def embed_query(self, input): return self(input)
    def embed_documents(self, input): return self(input)
    def is_legacy(self): return False

def collection():
    import chromadb
    col = chromadb.PersistentClient(path=str(CHROMA_DIR)).get_or_create_collection(
        "schema", embedding_function=_Embedder(), metadata={"hnsw:space": "cosine"})
    tables = table_descriptions()
    # Upsert changed descriptions and remove tables no longer in the dictionary.
    existing = col.get(include=["documents"])
    old = dict(zip(existing["ids"], existing.get("documents") or []))
    removed = [name for name in old if name not in tables]
    if removed: col.delete(ids=removed)
    changed = [(name, desc) for name, desc in tables.items() if old.get(name) != desc]
    if changed: col.upsert(ids=[x[0] for x in changed], documents=[x[1] for x in changed])
    return col

def tables_for(question: str, k: int = TOP_K) -> list[str]:
    if not question.strip() or k < 1: return []
    col = collection()
    res = col.query(query_embeddings=embed([question]).tolist(), n_results=min(k, col.count()), include=["distances"])
    names, dists = (res["ids"] or [[]])[0], (res["distances"] or [[]])[0]
    picked = list(dict.fromkeys(n for n, d in zip(names, dists) if d <= MAX_DISTANCE))
    # Add semantic join bridges, without exceeding four distinct tables.
    if "orders" in picked and "regions" in picked and "customers" in table_descriptions() and "customers" not in picked:
        picked.append("customers")
    if "order_items" in picked and "orders" not in picked and "orders" in table_descriptions(): picked.append("orders")
    return picked[:4]
