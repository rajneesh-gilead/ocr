"""
OCR-based PDF extraction for scanned documents.
Uses pdf2image to convert PDFs to images and Tesseract for OCR.
"""

import pytesseract
from pdf2image import convert_from_path
from pathlib import Path
from PIL import Image
import io
from utils.logger import logger


class OCRExtractor:
    """Extract text from scanned PDFs using OCR."""
    
    def __init__(self):
        self.pages_data = []
        self.text_content = ""
        self.metadata = {}
        self.ocr_confidence = []
    
    def check_ocr_availability(self) -> bool:
        """Check if Tesseract is installed and available."""
        try:
            pytesseract.get_tesseract_version()
            return True
        except Exception as e:
            logger.warning(f"Tesseract not found: {str(e)}")
            return False
    
    def extract_from_pdf(self, pdf_path: Path, dpi: int = 300) -> dict:
        """
        Extract text from PDF using OCR.
        
        Args:
            pdf_path: Path to the PDF file
            dpi: DPI for image conversion (higher = better quality but slower)
            
        Returns:
            Dictionary with extracted text and metadata
        """
        try:
            logger.info(f"Starting OCR extraction from: {pdf_path.name}")
            logger.info(f"DPI setting: {dpi}")
            
            # Check if Tesseract is available
            if not self.check_ocr_availability():
                logger.warning("Tesseract not available - using fallback method")
                return self._create_empty_result(pdf_path)
            
            # Convert PDF to images
            logger.info("Converting PDF pages to images...")
            images = convert_from_path(str(pdf_path), dpi=dpi)
            
            self.metadata = {
                "filename": pdf_path.name,
                "total_pages": len(images),
                "file_size": pdf_path.stat().st_size,
                "extraction_method": "OCR",
                "dpi": dpi
            }
            
            logger.info(f"Total pages: {self.metadata['total_pages']}")
            
            # Process each page with OCR
            for page_num, image in enumerate(images, 1):
                logger.info(f"Processing page {page_num}/{len(images)} with OCR...")
                
                try:
                    # Extract text using Tesseract
                    page_text = pytesseract.image_to_string(image)
                    
                    if page_text.strip():
                        self.pages_data.append({
                            "page_number": page_num,
                            "text": page_text,
                            "word_count": len(page_text.split()),
                            "confidence": "high" if len(page_text.split()) > 20 else "low"
                        })
                        self.text_content += f"\n{'='*80}\nPAGE {page_num}\n{'='*80}\n{page_text}\n"
                    else:
                        logger.warning(f"Page {page_num} returned empty text")
                        self.pages_data.append({
                            "page_number": page_num,
                            "text": "[No text extracted]",
                            "word_count": 0,
                            "confidence": "failed"
                        })
                    
                    if page_num % 5 == 0:
                        logger.info(f"Processed {page_num}/{len(images)} pages")
                
                except Exception as e:
                    logger.error(f"Error processing page {page_num}: {str(e)}")
                    self.pages_data.append({
                        "page_number": page_num,
                        "text": f"[Error: {str(e)}]",
                        "word_count": 0,
                        "confidence": "error"
                    })
            
            logger.info(f"OCR extraction complete. Processed {len(self.pages_data)} pages")
            
        except Exception as e:
            logger.error(f"Error during OCR extraction: {str(e)}")
            return self._create_empty_result(pdf_path)
        
        return self.get_extraction_result()
    
    def _create_empty_result(self, pdf_path: Path) -> dict:
        """Create empty result when extraction fails."""
        return {
            "metadata": {
                "filename": pdf_path.name,
                "total_pages": 0,
                "file_size": pdf_path.stat().st_size,
                "extraction_method": "failed",
                "error": "Could not extract text from PDF"
            },
            "pages": [],
            "full_text": "",
            "total_words": 0
        }
    
    def get_extraction_result(self) -> dict:
        """Get the extraction result as a dictionary."""
        return {
            "metadata": self.metadata,
            "pages": self.pages_data,
            "full_text": self.text_content,
            "total_words": len(self.text_content.split())
        }
    
    def save_to_txt(self, output_path: Path):
        """
        Save extracted text to a text file.
        
        Args:
            output_path: Path where to save the text file
        """
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                # Write metadata
                f.write("="*80 + "\n")
                f.write("PDF OCR EXTRACTION RESULT\n")
                f.write("="*80 + "\n\n")
                
                f.write("DOCUMENT METADATA\n")
                f.write("-"*80 + "\n")
                for key, value in self.metadata.items():
                    f.write(f"{key.upper()}: {value}\n")
                f.write("\n")
                
                # Write full text
                f.write("DOCUMENT CONTENT\n")
                f.write("="*80 + "\n")
                f.write(self.text_content if self.text_content else "[No text content extracted]\n")
            
            logger.info(f"Text saved successfully to: {output_path}")
            
        except Exception as e:
            logger.error(f"Error saving text to file: {str(e)}")
            raise
