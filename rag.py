"""Backward-compatible facade for the modular RAG implementation."""

from src.chunking import fixed_split, recursive_split
from src.embeddings import EMBED_MODEL, get_embedder
from src.generation import answer
from src.ingestion import ingest, is_indexed
from src.ocr import ocr
from src.parsers import parse
from src.retrieval import retrieve
from src.utils import (
    OVERLAP,
    QUERY_PREFIX,
    ROOT,
    SIZE,
    STRATEGIES,
    SUPPORTED_EXTENSIONS,
    safe_location as _safe_location,
)
from src.vector_store import collection, db, index_stats

__all__ = [
    "EMBED_MODEL",
    "OVERLAP",
    "QUERY_PREFIX",
    "ROOT",
    "SIZE",
    "STRATEGIES",
    "SUPPORTED_EXTENSIONS",
    "_safe_location",
    "answer",
    "collection",
    "db",
    "fixed_split",
    "get_embedder",
    "index_stats",
    "ingest",
    "is_indexed",
    "ocr",
    "parse",
    "recursive_split",
    "retrieve",
]
