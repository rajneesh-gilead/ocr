import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytesseract

from extractors.simple_extractor import SimpleExtractor


class SimpleExtractorTests(unittest.TestCase):
    def setUp(self):
        self.path = MagicMock(spec=Path)
        self.path.name = "document.pdf"
        self.path.stat.return_value.st_size = 100

    def pdf_with_pages(self, *pages):
        pdf = MagicMock()
        pdf.pages = list(pages)
        pdf.metadata = {}
        return pdf

    @patch("extractors.simple_extractor.sys.platform", "win32")
    @patch("extractors.simple_extractor.windows_ocr")
    @patch("extractors.simple_extractor.pdfplumber.open")
    def test_extracts_full_embedded_text_and_ocr_for_scanned_pages(self, open_pdf, ocr):
        embedded = MagicMock()
        embedded.extract_text.return_value = "Embedded " + "text " * 150
        scanned = MagicMock()
        scanned.extract_text.return_value = ""
        image = scanned.to_image.return_value.original
        open_pdf.return_value.__enter__.return_value = self.pdf_with_pages(embedded, scanned)
        ocr.image_to_string.return_value = "Recognized agreement text"

        result = SimpleExtractor().extract_pdf_info(self.path)

        self.assertIn(embedded.extract_text.return_value, result["content"])
        self.assertIn("Recognized agreement text", result["content"])
        self.assertEqual((result["embedded_text_pages"], result["ocr_pages"]), (1, 1))
        self.assertEqual(len(result["pages"]), 2)
        embedded.to_image.assert_not_called()
        image.close.assert_called_once()

    @patch("extractors.simple_extractor.sys.platform", "linux")
    @patch("extractors.simple_extractor.pytesseract.get_tesseract_version")
    @patch("extractors.simple_extractor.pdfplumber.open")
    def test_missing_tesseract_is_an_error(self, open_pdf, version):
        page = MagicMock()
        page.extract_text.return_value = ""
        open_pdf.return_value.__enter__.return_value = self.pdf_with_pages(page)
        version.side_effect = pytesseract.TesseractNotFoundError()

        with self.assertRaisesRegex(RuntimeError, "Install it"):
            SimpleExtractor().extract_pdf_info(self.path)

    @patch("extractors.simple_extractor.sys.platform", "win32")
    @patch("extractors.simple_extractor.windows_ocr.image_to_string", return_value="")
    @patch("extractors.simple_extractor.pdfplumber.open")
    def test_no_recognized_text_is_an_error(self, open_pdf, ocr):
        page = MagicMock()
        page.extract_text.return_value = ""
        open_pdf.return_value.__enter__.return_value = self.pdf_with_pages(page)

        with self.assertRaisesRegex(RuntimeError, "No text could be extracted"):
            SimpleExtractor().extract_pdf_info(self.path)

    @patch("extractors.simple_extractor.sys.platform", "win32")
    @patch("extractors.simple_extractor.windows_ocr.image_to_string", side_effect=RuntimeError("OCR failed"))
    @patch("extractors.simple_extractor.pdfplumber.open")
    def test_windows_ocr_failure_is_reported(self, open_pdf, ocr):
        page = MagicMock()
        page.extract_text.return_value = ""
        image = page.to_image.return_value.original
        open_pdf.return_value.__enter__.return_value = self.pdf_with_pages(page)

        with self.assertRaisesRegex(RuntimeError, "OCR failed"):
            SimpleExtractor().extract_pdf_info(self.path)
        image.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
