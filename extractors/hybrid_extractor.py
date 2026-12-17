"""
Hybrid PDF extractor that combines multiple extraction methods.
Falls back gracefully when certain tools are not available.
"""

import pdfplumber
from pdf2image import convert_from_path
from pathlib import Path
from utils.logger import logger


class HybridExtractor:
    """Extract text from PDFs using the best available method."""
    
    def __init__(self):
        self.pages_data = []
        self.text_content = ""
        self.metadata = {}
        self.extraction_method = None
    
    def extract_from_pdf(self, pdf_path: Path) -> dict:
        """
        Extract text from PDF using best available method.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary with extracted text and metadata
        """
        if not pdf_path.exists():
            logger.error(f"PDF file not found: {pdf_path}")
            return self._create_empty_result(pdf_path)
        
        try:
            logger.info(f"Starting extraction from: {pdf_path.name}")
            
            # Try pdfplumber first
            logger.info("Attempting text extraction with pdfplumber...")
            result = self._extract_with_pdfplumber(pdf_path)
            
            if result and result['total_words'] > 100:
                logger.info(f"Successfully extracted {result['total_words']} words using pdfplumber")
                return result
            
            # If pdfplumber didn't work well, try converting to images
            logger.info("Text extraction yielded limited results, converting to images...")
            result = self._extract_with_image_conversion(pdf_path)
            
            if result and result['total_words'] > 0:
                return result
            
            # Last resort: return what we got from pdfplumber
            logger.warning("Could not extract sufficient text from PDF")
            return result if result else self._create_empty_result(pdf_path)
            
        except Exception as e:
            logger.error(f"Error during extraction: {str(e)}", exc_info=True)
            return self._create_empty_result(pdf_path)
    
    def _extract_with_pdfplumber(self, pdf_path: Path) -> dict:
        """Extract using pdfplumber."""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                self.metadata = {
                    "filename": pdf_path.name,
                    "total_pages": len(pdf.pages),
                    "file_size": pdf_path.stat().st_size,
                    "extraction_method": "pdfplumber"
                }
                
                logger.info(f"PDF has {len(pdf.pages)} pages")
                
                for page_num, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text()
                    
                    if page_text:
                        self.pages_data.append({
                            "page_number": page_num,
                            "text": page_text,
                            "word_count": len(page_text.split())
                        })
                        self.text_content += f"\n{'='*80}\nPAGE {page_num}\n{'='*80}\n{page_text}\n"
                    
                    if page_num % 5 == 0:
                        logger.info(f"Processed {page_num}/{len(pdf.pages)} pages")
                
                self.extraction_method = "pdfplumber"
                logger.info(f"Extracted text from {len(self.pages_data)} pages")
                
                return self.get_extraction_result()
        
        except Exception as e:
            logger.error(f"pdfplumber extraction failed: {str(e)}")
            return None
    
    def _extract_with_image_conversion(self, pdf_path: Path) -> dict:
        """Extract by converting PDF to images and processing."""
        try:
            logger.info("Converting PDF to images for processing...")
            images = convert_from_path(str(pdf_path), dpi=150)
            
            self.metadata = {
                "filename": pdf_path.name,
                "total_pages": len(images),
                "file_size": pdf_path.stat().st_size,
                "extraction_method": "image_conversion"
            }
            
            logger.info(f"Converted {len(images)} pages to images")
            
            # Try to extract text from images using pdfplumber via images
            # (This is a workaround since OCR isn't available)
            for page_num, image in enumerate(images, 1):
                # Save temporary image and try to read it
                try:
                    # Try using PIL's OCR capability if available
                    image_data = image.convert('RGB')
                    logger.info(f"Processing image page {page_num}...")
                    
                    # Note: Without Tesseract, we can only get image info
                    self.pages_data.append({
                        "page_number": page_num,
                        "text": f"[Image page {page_num} - requires OCR for text extraction]",
                        "word_count": 0,
                        "image_size": f"{image.width}x{image.height}"
                    })
                    self.text_content += f"\nPAGE {page_num}: Image (requires OCR)\n"
                
                except Exception as e:
                    logger.error(f"Error processing image page {page_num}: {str(e)}")
            
            self.extraction_method = "image_conversion"
            return self.get_extraction_result()
        
        except Exception as e:
            logger.error(f"Image conversion extraction failed: {str(e)}")
            return None
    
    def _create_empty_result(self, pdf_path: Path) -> dict:
        """Create empty result when extraction fails."""
        return {
            "metadata": {
                "filename": pdf_path.name,
                "total_pages": 0,
                "file_size": pdf_path.stat().st_size,
                "extraction_method": "failed",
                "error": "Could not extract text from PDF - Tesseract OCR may be needed"
            },
            "pages": [],
            "full_text": "No text could be extracted from this PDF. This appears to be a scanned document that requires OCR (Optical Character Recognition) software to process.",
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
        """Save extracted text to a text file."""
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write("="*80 + "\n")
                f.write("PDF EXTRACTION RESULT\n")
                f.write("="*80 + "\n\n")
                
                f.write("DOCUMENT METADATA\n")
                f.write("-"*80 + "\n")
                for key, value in self.metadata.items():
                    f.write(f"{key.upper()}: {value}\n")
                f.write("\n")
                
                f.write("DOCUMENT CONTENT\n")
                f.write("="*80 + "\n")
                f.write(self.text_content if self.text_content else "[No text content extracted]\n")
            
            logger.info(f"Text saved successfully to: {output_path}")
            
        except Exception as e:
            logger.error(f"Error saving text to file: {str(e)}")
            raise
