"""
PDF Data Extraction - Main Script
Extracts information from PDF files and saves to text format.
"""

import argparse
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

from config.settings import INPUT_PDFS_DIR, OUTPUT_DATA_DIR
from extractors.simple_extractor import SimpleExtractor
from processors.data_processor import DataProcessor
from utils.logger import logger


def extract_and_save_pdf(pdf_path: Path):
    """Extract PDF and save results."""
    if not pdf_path.exists():
        logger.error(f"PDF not found: {pdf_path}")
        return False
    
    try:
        logger.info("="*80)
        logger.info(f"Processing: {pdf_path.name}")
        logger.info("="*80)
        
        extractor = SimpleExtractor()
        result = extractor.extract_pdf_info(pdf_path)
        
        # Save main extraction
        output_txt = OUTPUT_DATA_DIR / f"{pdf_path.stem}_extracted.txt"
        extractor.save_to_txt(output_txt)
        
        # Try to process additional data
        try:
            data_processor = DataProcessor()
            processed = data_processor.process_full_document({
                'metadata': result['metadata'],
                'pages': result['pages'],
                'full_text': '\n\n'.join(page['text'] for page in result['pages']),
                'total_words': sum(len(page['text'].split()) for page in result['pages'])
            })
            
            # Save processed data
            processed_txt = OUTPUT_DATA_DIR / f"{pdf_path.stem}_processed.txt"
            with open(processed_txt, 'w', encoding='utf-8') as f:
                f.write("="*80 + "\n")
                f.write("PROCESSED DATA SUMMARY\n")
                f.write("="*80 + "\n\n")
                f.write("Automatically identified fields are estimates; verify them against the PDF.\n\n")
                
                f.write("DOCUMENT METADATA\n")
                f.write("-"*80 + "\n")
                for key, value in processed.get('document_fields', {}).items():
                    f.write(f"{key.upper()}: {value}\n")
                
                f.write("\n\nDOCUMENT STRUCTURE\n")
                f.write("-"*80 + "\n")
                f.write(f"Total Pages: {processed.get('page_count')}\n")
                f.write(f"Total Words: {processed.get('total_words')}\n")
                f.write(f"Key Terms Found: {len(processed.get('definitions', {}))}\n")
                
                if processed.get('sections'):
                    f.write("\nSections Identified:\n")
                    for section_name in list(processed.get('sections', {}).keys())[:5]:
                        f.write(f"  - {section_name}\n")
            
            logger.info(f"Processed data saved")
        except Exception as e:
            logger.warning(f"Could not process additional data: {str(e)}")
        
        # Create summary
        summary_txt = OUTPUT_DATA_DIR / f"{pdf_path.stem}_summary.txt"
        with open(summary_txt, 'w', encoding='utf-8') as f:
            f.write("="*80 + "\n")
            f.write("EXTRACTION SUMMARY\n")
            f.write("="*80 + "\n\n")
            f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"File: {pdf_path.name}\n")
            f.write(f"File Size: {result['metadata'].get('file_size_mb')} MB\n")
            f.write(f"Total Pages: {result['metadata'].get('total_pages')}\n")
            f.write(f"Extracted Text Pages: {result['text_extracted_pages']}\n")
            f.write(f"Embedded Text Pages: {result['embedded_text_pages']}\n")
            f.write(f"OCR Text Pages: {result['ocr_pages']}\n\n")
            
            f.write("STATUS:\n")
            f.write("-"*80 + "\n")
            f.write(f"Extracted text from {result['text_extracted_pages']} of {result['metadata']['total_pages']} pages.\n")
            if result['text_extracted_pages'] < result['metadata']['total_pages']:
                f.write("Some pages produced no text; review them in the original PDF.\n")
            if result['ocr_pages']:
                f.write("OCR text may contain errors; verify important details against the original PDF.\n")
            
            f.write("\n\nOUTPUT FILES GENERATED:\n")
            f.write("-"*80 + "\n")
            f.write(f"1. {pdf_path.stem}_extracted.txt - Full extracted content\n")
            f.write(f"2. {pdf_path.stem}_processed.txt - Processed data summary\n")
            f.write(f"3. {pdf_path.stem}_summary.txt - This summary report\n")
        
        logger.info("All files saved successfully")
        logger.info(f"Output: {OUTPUT_DATA_DIR.name}/")
        logger.info("="*80)
        
        return True
        
    except Exception as e:
        logger.error(f"Error: {str(e)}", exc_info=True)
        return False


def main():
    """Main function."""
    parser = argparse.ArgumentParser(description="Extract text from PDFs.")
    parser.add_argument("pdf_files", nargs="*", type=Path, help="PDF files to process (defaults to input_pdfs)")
    args = parser.parse_args()
    logger.info("PDF Extraction System Starting")
    logger.info(f"Input: {INPUT_PDFS_DIR}")
    logger.info(f"Output: {OUTPUT_DATA_DIR}")
    logger.info("")
    
    pdf_files = args.pdf_files or list(INPUT_PDFS_DIR.glob("*.pdf"))
    if not pdf_files:
        logger.warning(f"No PDF files found in {INPUT_PDFS_DIR}")
        return 1
    
    logger.info(f"Found {len(pdf_files)} PDF file(s)\n")
    
    successful = 0
    for pdf_file in pdf_files:
        if extract_and_save_pdf(pdf_file):
            successful += 1
        logger.info("")
    
    logger.info(f"COMPLETE: {successful}/{len(pdf_files)} files processed successfully")
    return 0 if successful == len(pdf_files) else 1


if __name__ == "__main__":
    sys.exit(main())
