import pdfplumber
from pathlib import Path
from utils.logger import logger


class TextExtractor:
    """Extract text from PDF files using pdfplumber."""
    
    def __init__(self):
        self.pages_data = []
        self.text_content = ""
        self.metadata = {}
    
    def extract_from_pdf(self, pdf_path: Path) -> dict:
        """
        Extract all text and metadata from a PDF file.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary containing extracted text, metadata, and page information
        """
        try:
            logger.info(f"Starting extraction from: {pdf_path.name}")
            
            with pdfplumber.open(pdf_path) as pdf:
                self.metadata = {
                    "filename": pdf_path.name,
                    "total_pages": len(pdf.pages),
                    "file_size": pdf_path.stat().st_size,
                    "created_date": str(pdf_path.stat().st_ctime)
                }
                
                logger.info(f"Total pages: {self.metadata['total_pages']}")
                
                # Extract text from each page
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
                        logger.info(f"Processed {page_num}/{self.metadata['total_pages']} pages")
                
                logger.info(f"Successfully extracted text from {len(self.pages_data)} pages")
                
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {str(e)}")
            raise
        
        return self.get_extraction_result()
    
    def extract_tables(self, pdf_path: Path) -> list:
        """
        Extract tables from PDF.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            List of extracted tables
        """
        tables_data = []
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    tables = page.extract_tables()
                    if tables:
                        for table_num, table in enumerate(tables, 1):
                            tables_data.append({
                                "page_number": page_num,
                                "table_number": table_num,
                                "data": table
                            })
                            logger.info(f"Found table on page {page_num}")
            
            logger.info(f"Extracted {len(tables_data)} tables total")
            
        except Exception as e:
            logger.error(f"Error extracting tables: {str(e)}")
        
        return tables_data
    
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
                f.write("PDF EXTRACTION RESULT\n")
                f.write("="*80 + "\n\n")
                
                f.write("DOCUMENT METADATA\n")
                f.write("-"*80 + "\n")
                for key, value in self.metadata.items():
                    f.write(f"{key.upper()}: {value}\n")
                f.write("\n")
                
                # Write full text
                f.write("DOCUMENT CONTENT\n")
                f.write("="*80 + "\n")
                f.write(self.text_content)
            
            logger.info(f"Text saved successfully to: {output_path}")
            
        except Exception as e:
            logger.error(f"Error saving text to file: {str(e)}")
            raise
