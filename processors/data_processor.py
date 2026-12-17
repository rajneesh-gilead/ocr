import re
from typing import Dict, List, Any
from utils.logger import logger


class DataProcessor:
    """Process and structure extracted PDF data."""
    
    def __init__(self):
        self.processed_data = {}
    
    def extract_metadata_fields(self, text: str) -> Dict[str, Any]:
        """
        Extract key metadata fields from document text.
        
        Args:
            text: Full document text
            
        Returns:
            Dictionary with extracted metadata
        """
        metadata = {}
        
        # Extract title (first few lines with capital letters)
        title_match = re.search(r'^([A-Z][A-Z\s]+)$', text, re.MULTILINE)
        if title_match:
            metadata['title'] = title_match.group(1).strip()
        
        # Extract effective date
        date_patterns = [
            r'Effective Date[:\s]+(?:Final\s+)?(\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4})',
            r'(\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4})'
        ]
        
        for pattern in date_patterns:
            date_match = re.search(pattern, text, re.IGNORECASE)
            if date_match:
                metadata['effective_date'] = date_match.group(1)
                break
        
        # Extract version number
        version_match = re.search(
            r'^\s*Version(?:\s+Number)?\s*:?\s*(\d+\.\d+)\b',
            text, re.IGNORECASE | re.MULTILINE
        )
        if version_match:
            metadata['version'] = version_match.group(1)
        
        # Extract parties involved
        party_match = re.search(
            r'\bby and between\s+([A-Z][A-Za-z\s.&\'-]{1,150}?)'
            r'\s+and\s+([A-Z][A-Za-z .&\'-]{1,150}?)'
            r'(?=\s+for the\b|[,;\r\n]|$)',
            text, re.IGNORECASE
        )
        if party_match:
            metadata['parties'] = [
                ' '.join(party_match.group(index).split()) for index in (1, 2)
            ]
        
        return metadata
    
    def extract_definitions(self, text: str) -> Dict[str, str]:
        """
        Extract glossary/definitions from document.
        
        Args:
            text: Full document text
            
        Returns:
            Dictionary of terms and their definitions
        """
        definitions = {}
        
        # Look for GLOSSARY section
        glossary_match = re.search(
            r'GLOSSARY[^\n]*\n(.*?)(?=\n\d\.|CLINICAL|$)',
            text,
            re.IGNORECASE | re.DOTALL
        )
        
        if glossary_match:
            glossary_text = glossary_match.group(1)
            
            # Find bold terms (usually capitalized followed by colon)
            term_pattern = r'\n([A-Z][A-Za-z\s]+?)\s*\(?"([^"]+)"\)?:\s*([^\n]+(?:\n(?!\n)[^\n]+)*)'
            
            for match in re.finditer(term_pattern, glossary_text):
                term = match.group(1).strip()
                definition = match.group(3).strip()
                
                if term and len(term) > 2:
                    definitions[term] = definition
        
        return definitions
    
    def extract_sections(self, text: str) -> Dict[str, str]:
        """
        Extract major sections from document.
        
        Args:
            text: Full document text
            
        Returns:
            Dictionary of section titles and their content
        """
        sections = {}
        
        # Match numbered sections like "3. SECTION TITLE"
        section_pattern = r'\n(\d+)\.\s+([A-Z][A-Z\s]+?)(?:\n(?:\d+\.\d+\.|[A-Z]|PAGE)|\n\d+\. |\Z)'
        
        matches = list(re.finditer(section_pattern, text, re.DOTALL))
        
        for i, match in enumerate(matches):
            section_num = match.group(1)
            section_title = match.group(2).strip()
            
            # Get content until next section
            start_pos = match.end()
            if i + 1 < len(matches):
                end_pos = matches[i + 1].start()
            else:
                end_pos = len(text)
            
            section_content = text[start_pos:end_pos].strip()[:500]  # First 500 chars
            
            sections[f"Section {section_num}"] = {
                "title": section_title,
                "preview": section_content
            }
        
        return sections
    
    def extract_tables_as_dicts(self, tables_list: List[List[List[str]]]) -> List[Dict]:
        """
        Convert extracted table data to structured dictionaries.
        
        Args:
            tables_list: List of tables from PDF
            
        Returns:
            List of dictionaries representing tables
        """
        processed_tables = []
        
        for table_idx, table in enumerate(tables_list, 1):
            if not table:
                continue
            
            # Assume first row is header
            headers = table[0]
            rows = table[1:]
            
            table_dict = {
                "table_number": table_idx,
                "headers": headers,
                "rows": rows,
                "row_count": len(rows),
                "column_count": len(headers)
            }
            
            processed_tables.append(table_dict)
        
        return processed_tables
    
    def process_full_document(self, extraction_result: Dict) -> Dict:
        """
        Process complete extracted document.
        
        Args:
            extraction_result: Result from TextExtractor
            
        Returns:
            Fully processed and structured data
        """
        full_text = extraction_result['full_text']
        
        self.processed_data = {
            "metadata": extraction_result['metadata'],
            "document_fields": self.extract_metadata_fields(full_text),
            "definitions": self.extract_definitions(full_text),
            "sections": self.extract_sections(full_text),
            "page_count": len(extraction_result['pages']),
            "total_words": extraction_result['total_words']
        }
        
        logger.info(f"Processed data: {len(self.processed_data)} main sections")
        
        return self.processed_data
