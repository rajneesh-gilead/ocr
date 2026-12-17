# Quick Start Guide - PDF Extraction System

## 🚀 Fast Setup (5 minutes)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Add Your PDFs
Place your PDF files in:
```
pdf_extraction_system/input_pdfs/
```

### Step 3: Run Extraction
```bash
python main.py
```

### Step 4: Check Results
Your extracted data will be in:
```
pdf_extraction_system/output_data/
```

---

## 📋 Output Files Explained

| File | Contains | Use Case |
|------|----------|----------|
| `*_extracted.txt` | Full document analysis | Complete document review |
| `*_processed.txt` | Structured data summary | Data integration |
| `*_summary.txt` | Status & statistics | Quick overview |
| `extraction.log` | Detailed logs | Troubleshooting |

---

## 🎯 For Text-Based PDFs

**Works immediately after installation.** No additional software needed.

```bash
python main.py
```

✓ Automatically extracts text
✓ Identifies tables and structure
✓ Extracts metadata

---

## 🖼️ For Scanned PDFs (Image-Based)

The system detects these automatically and uses Windows OCR locally on Windows.
Windows PowerShell and a Windows OCR language matching your user language
preferences are required. Tesseract is not required on Windows.

On Linux and macOS, install Tesseract and its English language data. Then run:
```bash
python main.py
```

For a PDF elsewhere, provide its full path:

```powershell
python main.py "C:\Users\rrai1\Downloads\sample_agreement4.pdf"
```

The main command does not need Poppler. OCR can misread text and tables; verify
important details against the original PDF.

---

## 📊 Example Usage

### Process Single PDF
```bash
python main.py
```

### Check Logs
```bash
# Windows
type output_data\extraction.log

# Linux/Mac
cat output_data/extraction.log
```

### View Results
```bash
# Windows
type output_data\sample_agreement4_extracted.txt

# Linux/Mac
cat output_data/sample_agreement4_extracted.txt
```

---

## ⚙️ Configuration

Edit `config/settings.py` to customize extraction behavior:

```python
# Change these settings as needed
INPUT_PDFS_DIR = "your_input_folder"
OUTPUT_DATA_DIR = "your_output_folder"

# OCR settings
PDF_SETTINGS = {
    "ocr": {
        "language": "eng",  # Change to other languages if needed
        "config": "--psm 3"
    }
}
```

---

## 🔍 Troubleshooting

### "No text extracted from PDF"
→ On Windows, check that an OCR language is installed in Windows settings.
  On Linux and macOS, install Tesseract-OCR.

### "pytesseract.pytesseract.TesseractNotFoundError"
→ Tesseract-OCR not installed or not in PATH.
   **Solution**: Reinstall and add to PATH environment variable.

### Slow Processing
→ Normal for large PDFs with OCR. Expect ~1-3 seconds per page.

### Module Import Error
→ Run: `pip install -r requirements.txt`

---

## 💡 Tips

1. **Large PDFs**: Processing large PDFs takes time. Be patient!
2. **Multiple Files**: Place multiple PDFs in `input_pdfs/` folder. The system processes them all.
3. **Quality Matters**: Better quality scans = better OCR results.
4. **Language Support**: Change `config/settings.py` for other languages.

---

## 📞 Support

If something goes wrong:
1. Check `output_data/extraction.log` for error details
2. Ensure all files are in correct directories
3. Verify Python and dependencies are properly installed
4. For scanned PDFs, confirm Tesseract-OCR is installed

---

**Version**: 1.0.0  
**Status**: Ready to Use  
**Last Updated**: December 2026
