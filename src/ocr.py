"""OCR support for images and scanned PDF pages."""

import os

import pytesseract
from PIL import Image


if tesseract_cmd := os.getenv("TESSERACT_CMD"):
    pytesseract.pytesseract.tesseract_cmd = tesseract_cmd


def ocr(img: Image.Image) -> str:
    img = img.convert("L")
    img = img.resize((img.width * 3, img.height * 3))
    return pytesseract.image_to_string(img, config="--psm 6")
