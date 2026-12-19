"""Persistent ChromaDB client and collection helpers."""

from typing import Any

import chromadb

from .utils import ROOT, STRATEGIES


DATABASE_PATH = ROOT / "storage" / "chroma_db"
db = chromadb.PersistentClient(path=str(DATABASE_PATH))


def collection(strategy: str) -> Any:
    if strategy not in STRATEGIES:
        raise ValueError(f"Unknown chunking strategy: {strategy}")
    return db.get_or_create_collection(
        f"finance_{strategy}", metadata={"hnsw:space": "cosine"}
    )


def index_stats() -> dict[str, int]:
    """Return vector counts for the two active chunking indexes."""
    return {strategy: collection(strategy).count() for strategy in STRATEGIES}
