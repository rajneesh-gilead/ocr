"""
Extract embedded PDF text and use OCR for image-based pages.
"""

from pathlib import Path
import sys

import pdfplumber
import pytesseract

from config.settings import PDF_SETTINGS
from extractors import windows_ocr
from utils.logger import logger


class SimpleExtractor:
    """Extract complete text from each page of a PDF."""

    def __init__(self):
        self.metadata = {}
        self.text_content = ""
        self.pdf_info = {}

    def extract_pdf_info(self, pdf_path: Path) -> dict:
        logger.info(f"Opening PDF: {pdf_path.name}")
        pages = []
        embedded_pages = 0
        ocr_pages = 0
        ocr_checked = False

        with pdfplumber.open(pdf_path) as pdf:
            self.metadata = {
                "filename": pdf_path.name,
                "total_pages": len(pdf.pages),
                "file_size_bytes": pdf_path.stat().st_size,
                "file_size_mb": round(pdf_path.stat().st_size / (1024 * 1024), 2),
            }
            self.pdf_info = dict(pdf.metadata or {})

            for page_num, page in enumerate(pdf.pages, 1):
                text = page.extract_text() or ""
                if text.strip():
                    embedded_pages += 1
                else:
                    if sys.platform != "win32" and not ocr_checked:
                        try:
                            pytesseract.get_tesseract_version()
                        except pytesseract.TesseractNotFoundError as exc:
                            raise RuntimeError(
                                "Scanned pages require Tesseract OCR. Install it and add "
                                "tesseract.exe to PATH, then run the extraction again."
                            ) from exc
                        ocr_checked = True
                    logger.info(f"Running OCR on page {page_num}/{len(pdf.pages)}")
                    image = page.to_image(resolution=300).original
                    try:
                        if sys.platform == "win32":
                            text = windows_ocr.image_to_string(image)
                        else:
                            text = pytesseract.image_to_string(
                                image,
                                lang=PDF_SETTINGS["ocr"]["language"],
                                config=PDF_SETTINGS["ocr"]["config"],
                            )
                    finally:
                        image.close()
                    if text.strip():
                        ocr_pages += 1
                    else:
                        logger.warning(f"No text extracted from page {page_num}; it may be blank or unreadable")

                pages.append({"page_number": page_num, "text": text})

        if not any(page["text"].strip() for page in pages):
            raise RuntimeError("No text could be extracted from the PDF.")

        self.text_content = "\n\n".join(
            f"PAGE {page['page_number']}:\n{'-' * 80}\n{page['text']}"
            for page in pages
        )
        return {
            "metadata": self.metadata,
            "pdf_info": self.pdf_info,
            "content": self.text_content,
            "pages": pages,
            "text_extracted_pages": embedded_pages + ocr_pages,
            "embedded_text_pages": embedded_pages,
            "ocr_pages": ocr_pages,
        }

    def save_to_txt(self, output_path: Path):
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as file:
            file.write(self.text_content)
        logger.info(f"Information saved to: {output_path}")
