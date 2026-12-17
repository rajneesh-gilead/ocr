import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_PDFS_DIR = BASE_DIR / "input_pdfs"
OUTPUT_DATA_DIR = BASE_DIR / "output_data"

PDF_SETTINGS = {
    "text_extraction": {
        "engine": "pdfplumber",
        "preserve_format": True,
        "include_tables": True
    },
    "table_extraction": {
        "flavor": "lattice",
        "split_text": True
    },
    "ocr": {
        "language": "eng",
        "config": "--psm 3"
    }
}

FIELD_EXTRACTION = {
    "agreement": {
        "title_pattern": r"^[A-Z][A-Z\s]+$",
        "effective_date_pattern": r"\d{1,2}\s(?:January|February|March|April|May|June|July|August|September|October|November|December)\s\d{4}",
        "version_pattern": r"Version\s+(\d+\.\d+)"
    },
    "definitions": {
        "term_pattern": r"^([A-Z][A-Za-z\s]+):\s",
        "max_definition_lines": 10
    }
}

LOGGING = {
    "level": "INFO",
    "format": "%(asctime)s - %(levelname)s - %(message)s",
    "file": BASE_DIR / "output_data" / "extraction.log"
}

VALIDATION = {
    "required_fields": ["title", "effective_date"],
    "date_formats": ["%d %B %Y", "%Y-%m-%d", "%m/%d/%Y"],
    "confidence_threshold": 0.7
}
