"""Document ingestion and upsert into the Fixed and Recursive indexes."""

import hashlib
from pathlib import Path

from .chunking import fixed_split, recursive_split
from .embeddings import get_embedder
from .parsers import parse
from .utils import SUPPORTED_EXTENSIONS, safe_location
from .vector_store import collection


def is_indexed(name: str, data: bytes) -> bool:
    """Return whether unchanged content is present in both strategy indexes."""
    file_hash = hashlib.sha256(data).hexdigest()
    for strategy in ("fixed", "recursive"):
        result = collection(strategy).get(
            where={"file": name}, include=["metadatas"]
        )
        metadatas = result["metadatas"] or []
        if not metadatas or any(
            not metadata or metadata.get("source_hash") != file_hash
            for metadata in metadatas
        ):
            return False
    return True


def ingest(name: str, data: bytes) -> dict[str, int]:
    """Add a file to both strategy-specific indexes; repeated uploads update in place."""
    ext = Path(name).suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: {name}")
    file_hash = hashlib.sha256(data).hexdigest()
    file_key = hashlib.sha256(name.casefold().encode("utf-8")).hexdigest()[:16]
    pages = parse(name, data)
    splitters = {"fixed": fixed_split, "recursive": recursive_split}
    counts = {}

    for strategy, split in splitters.items():
        ids, docs, metadatas = [], [], []
        for location, text in pages:
            for index, chunk in enumerate(split(text)):
                if chunk.strip():
                    ids.append(
                        f"{file_key}-{file_hash}-{safe_location(location)}-{index}"
                    )
                    docs.append(chunk.strip())
                    metadatas.append(
                        {
                            "file": name,
                            "location": location,
                            "file_type": ext.lstrip("."),
                            "chunk_index": index,
                            "source_hash": file_hash,
                        }
                    )

        if not docs:
            raise ValueError(f"No text could be extracted from {name}.")

        embedder = get_embedder()
        col = collection(strategy)
        for offset in range(0, len(docs), 500):
            batch = docs[offset : offset + 500]
            col.upsert(
                ids=ids[offset : offset + 500],
                documents=batch,
                metadatas=metadatas[offset : offset + 500],
                embeddings=embedder.encode(batch, normalize_embeddings=True).tolist(),
            )
        new_ids = set(ids)
        existing = col.get(where={"file": name}, include=["metadatas"])
        stale_ids = [
            chunk_id for chunk_id in existing["ids"] if chunk_id not in new_ids
        ]
        if stale_ids:
            col.delete(ids=stale_ids)
        counts[strategy] = len(docs)
    return counts
