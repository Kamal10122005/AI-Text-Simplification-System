
import io
from pathlib import Path

import pymupdf
import pytesseract
from PIL import Image


# Tesseract configuration
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

SUPPORTED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg"}

OCR_LANGUAGES = {
    "english": "eng",
    "tamil": "tam",
    "hindi": "hin",
    "english+tamil": "eng+tam",
    "english+hindi": "eng+hin",
}


def extract_pdf(file_path: str, language: str = "english") -> list:
    """Extract text from normal and scanned PDF pages."""

    path = Path(file_path)

    if path.suffix.lower() != ".pdf":
        raise ValueError("Expected a PDF file.")

    if language not in OCR_LANGUAGES:
        raise ValueError("Unsupported OCR language.")

    results = []
    document = pymupdf.open(path)

    try:
        for page_index, page in enumerate(document):
            text = page.get_text("text").strip()
            extraction_method = "text"

            # OCR fallback for scanned or image-only pages
            if len(text) < 30:
                pixmap = page.get_pixmap(
                    matrix=pymupdf.Matrix(2, 2),
                    alpha=False,
                )

                image = Image.open(
                    io.BytesIO(pixmap.tobytes("png"))
                )

                text = pytesseract.image_to_string(
                    image,
                    lang=OCR_LANGUAGES[language],
                ).strip()

                extraction_method = "ocr"

            if text:
                results.append({
                    "text": text,
                    "page_number": page_index + 1,
                    "source_file": path.name,
                    "extraction_method": extraction_method,
                })

    finally:
        document.close()

    return results


def extract_image(file_path: str, language: str = "english") -> list:
    """Extract text from JPG and PNG images."""

    path = Path(file_path)

    if path.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
        raise ValueError("Expected a PNG or JPG image.")

    if language not in OCR_LANGUAGES:
        raise ValueError("Unsupported OCR language.")

    with Image.open(path) as image:
        text = pytesseract.image_to_string(
            image,
            lang=OCR_LANGUAGES[language],
        ).strip()

    if not text:
        return []

    return [{
        "text": text,
        "page_number": 1,
        "source_file": path.name,
        "extraction_method": "ocr",
    }]


def process_document(file_path: str, language: str = "english") -> list:
    """Route supported documents to the correct extractor."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    extension = path.suffix.lower()

    if extension == ".pdf":
        return extract_pdf(str(path), language)

    if extension in {".png", ".jpg", ".jpeg"}:
        return extract_image(str(path), language)

    raise ValueError(f"Unsupported file format: {extension}")
