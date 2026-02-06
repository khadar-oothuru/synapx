"""
Document extraction service for PDF and TXT files.
Uses pdfplumber for PDF extraction and pytesseract for OCR.
"""

import io
import logging
from typing import Tuple
import pdfplumber

logger = logging.getLogger(__name__)


class DocumentExtractor:
    """Extracts text content from PDF and TXT documents."""
    
    @staticmethod
    def detect_file_type(filename: str) -> str:
        """Detect file type from filename extension."""
        filename_lower = filename.lower()
        if filename_lower.endswith(".pdf"):
            return "pdf"
        elif filename_lower.endswith(".txt"):
            return "txt"
        else:
            raise ValueError(f"Unsupported file type: {filename}")
    
    @staticmethod
    def extract_from_pdf(file_bytes: bytes) -> str:
        """
        Extract text from a PDF file using pdfplumber.
        
        Args:
            file_bytes: Raw bytes of the PDF file
            
        Returns:
            Extracted text content
        """
        text_content = []
        
        try:
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    # Extract text from page
                    page_text = page.extract_text()
                    if page_text:
                        text_content.append(f"--- Page {page_num} ---\n{page_text}")
                    
                    # Try to extract tables
                    tables = page.extract_tables()
                    for table_idx, table in enumerate(tables):
                        if table:
                            table_text = DocumentExtractor._format_table(table)
                            text_content.append(f"\n[Table {table_idx + 1}]:\n{table_text}")
        except Exception as e:
            logger.error(f"Error extracting PDF: {e}")
            raise ValueError(f"Failed to extract PDF content: {str(e)}")
        
        return "\n".join(text_content)
    
    @staticmethod
    def _format_table(table: list) -> str:
        """Format a table as text."""
        formatted_rows = []
        for row in table:
            if row:
                # Clean up None values and join cells
                cells = [str(cell).strip() if cell else "" for cell in row]
                formatted_rows.append(" | ".join(cells))
        return "\n".join(formatted_rows)
    
    @staticmethod
    def extract_from_txt(file_bytes: bytes) -> str:
        """
        Extract text from a TXT file.
        
        Args:
            file_bytes: Raw bytes of the TXT file
            
        Returns:
            Text content
        """
        try:
            # Try UTF-8 first, then fall back to latin-1
            try:
                return file_bytes.decode("utf-8")
            except UnicodeDecodeError:
                return file_bytes.decode("latin-1")
        except Exception as e:
            logger.error(f"Error reading TXT file: {e}")
            raise ValueError(f"Failed to read TXT content: {str(e)}")
    
    @staticmethod
    def is_scanned_pdf(file_bytes: bytes) -> bool:
        """
        Check if a PDF appears to be scanned (image-based).
        
        Args:
            file_bytes: Raw bytes of the PDF file
            
        Returns:
            True if the PDF appears to be scanned
        """
        try:
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                if not pdf.pages:
                    return True
                
                # Check first page for text
                first_page = pdf.pages[0]
                text = first_page.extract_text()
                
                # If very little text is found, it's likely scanned
                if not text or len(text.strip()) < 50:
                    return True
                
                return False
        except Exception:
            return True
    
    @staticmethod
    def extract_with_ocr(file_bytes: bytes) -> str:
        """
        Extract text from a scanned PDF using OCR.
        
        Args:
            file_bytes: Raw bytes of the PDF file
            
        Returns:
            OCR extracted text
        """
        try:
            from pdf2image import convert_from_bytes
            import pytesseract
            
            # Convert PDF pages to images
            images = convert_from_bytes(file_bytes)
            
            text_content = []
            for page_num, image in enumerate(images, 1):
                # Run OCR on each page
                page_text = pytesseract.image_to_string(image)
                if page_text.strip():
                    text_content.append(f"--- Page {page_num} (OCR) ---\n{page_text}")
            
            return "\n".join(text_content)
        except ImportError:
            logger.warning("OCR dependencies not available, skipping OCR")
            return ""
        except Exception as e:
            logger.error(f"OCR extraction failed: {e}")
            return ""
    
    def extract(self, file_bytes: bytes, filename: str) -> Tuple[str, str]:
        """
        Extract text from a document file.
        
        Args:
            file_bytes: Raw bytes of the file
            filename: Original filename
            
        Returns:
            Tuple of (extracted_text, extraction_method)
        """
        file_type = self.detect_file_type(filename)
        
        if file_type == "txt":
            text = self.extract_from_txt(file_bytes)
            return text, "txt_direct"
        
        elif file_type == "pdf":
            # First try native PDF extraction
            text = self.extract_from_pdf(file_bytes)
            
            # If little text found, try OCR
            if len(text.strip()) < 100:
                logger.info(f"Attempting OCR for {filename}")
                ocr_text = self.extract_with_ocr(file_bytes)
                if ocr_text:
                    return ocr_text, "pdf_ocr"
            
            return text, "pdf_native"
        
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
