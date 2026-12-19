"""Lazy loading of the sentence-transformer embedding model."""

from functools import lru_cache

from sentence_transformers import SentenceTransformer


EMBED_MODEL = "BAAI/bge-small-en-v1.5"


@lru_cache(maxsize=1)
def get_embedder() -> SentenceTransformer:
    """Load the embedding model only when indexing or querying is first requested."""
    return SentenceTransformer(EMBED_MODEL)
