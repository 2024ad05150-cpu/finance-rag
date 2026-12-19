"""Text splitting strategies used by the two retrieval indexes."""

from .utils import OVERLAP, SIZE


def fixed_split(text: str) -> list[str]:
    if not text:
        return []
    step = SIZE - OVERLAP
    return [text[i : i + SIZE] for i in range(0, len(text), step)]


def recursive_split(
    text: str, seps: tuple[str, ...] = ("\n\n", "\n", ". ", " ")
) -> list[str]:
    """Split near natural boundaries while retaining overlap between adjacent chunks."""
    chunks, start = [], 0
    while start < len(text):
        end = min(start + SIZE, len(text))
        if end < len(text):
            for sep in seps:
                cut = text.rfind(sep, start + SIZE // 2, end)
                if cut != -1:
                    end = cut + len(sep)
                    break
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = end - OVERLAP
        space = text.find(" ", start, end)
        if space != -1:
            start = space + 1
    return chunks
