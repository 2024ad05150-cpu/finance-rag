"""Semantic search over the selected ChromaDB strategy collection."""

from typing import Any

from .embeddings import get_embedder
from .utils import QUERY_PREFIX, STRATEGIES
from .vector_store import collection


def retrieve(question: str, strategy: str, k: int) -> list[dict[str, Any]]:
    if strategy not in STRATEGIES:
        raise ValueError(f"Unknown chunking strategy: {strategy}")
    if k < 1:
        raise ValueError("Top-k must be at least 1.")
    col = collection(strategy)
    if col.count() == 0:
        return []
    vec = get_embedder().encode(
        [QUERY_PREFIX + question], normalize_embeddings=True
    ).tolist()
    result = col.query(query_embeddings=vec, n_results=min(k, col.count()))
    return [
        {
            "chunk_id": chunk_id,
            "text": text,
            **metadata,
            "similarity": round(1 - distance, 4),
        }
        for chunk_id, text, metadata, distance in zip(
            result["ids"][0],
            result["documents"][0],
            result["metadatas"][0],
            result["distances"][0],
        )
    ]
