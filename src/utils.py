"""Shared paths and immutable RAG configuration."""

import re

from . import ROOT


QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
STRATEGIES = ("fixed", "recursive")
SIZE, OVERLAP = 1000, 150
SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".png", ".jpg", ".jpeg"}


def safe_location(location: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]+", "-", location).strip("-") or "content"
