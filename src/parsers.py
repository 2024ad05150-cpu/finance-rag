"""Extract text from PDFs, text files, and image documents."""

import io
from pathlib import Path

import fitz
from PIL import Image

from .ocr import ocr
from .utils import SUPPORTED_EXTENSIONS


def parse(name: str, data: bytes) -> list[tuple[str, str]]:
    """Extract text with page/image location labels from supported file formats."""
    ext = Path(name).suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: {name}")
    if ext == ".txt":
        return [("text", data.decode("utf-8-sig", errors="replace"))]
    if ext in {".png", ".jpg", ".jpeg"}:
        with Image.open(io.BytesIO(data)) as img:
            return [("image", ocr(img))]

    pages = []
    with fitz.open(stream=data, filetype="pdf") as doc:
        for i, page in enumerate(doc, 1):
            text = page.get_text()
            if len(text.strip()) < 30:
                pix = page.get_pixmap(dpi=200)
                with Image.open(io.BytesIO(pix.tobytes("png"))) as img:
                    text = ocr(img)
            pages.append((f"page {i}", text))
    return pages
