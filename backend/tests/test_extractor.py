"""Tests for the document extraction service."""

import pytest
from app.services.extractor import DocumentExtractor


class TestDocumentExtractor:
    """Test cases for DocumentExtractor."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = DocumentExtractor()
    
    def test_detect_pdf_file_type(self):
        """Test PDF file type detection."""
        assert self.extractor.detect_file_type("document.pdf") == "pdf"
        assert self.extractor.detect_file_type("DOCUMENT.PDF") == "pdf"
        assert self.extractor.detect_file_type("my.claim.pdf") == "pdf"
    
    def test_detect_txt_file_type(self):
        """Test TXT file type detection."""
        assert self.extractor.detect_file_type("document.txt") == "txt"
        assert self.extractor.detect_file_type("DOCUMENT.TXT") == "txt"
    
    def test_unsupported_file_type(self):
        """Test unsupported file type raises error."""
        with pytest.raises(ValueError):
            self.extractor.detect_file_type("document.docx")
        
        with pytest.raises(ValueError):
            self.extractor.detect_file_type("document.jpg")
    
    def test_extract_from_txt(self):
        """Test TXT extraction."""
        content = b"This is a test FNOL document.\nPolicy: 12345"
        result = self.extractor.extract_from_txt(content)
        
        assert "test FNOL document" in result
        assert "Policy: 12345" in result
    
    def test_extract_from_txt_utf8(self):
        """Test TXT extraction with UTF-8 encoding."""
        content = "Special characters: é, ñ, ü".encode("utf-8")
        result = self.extractor.extract_from_txt(content)
        
        assert "é" in result
        assert "ñ" in result
    
    def test_extract_method_txt(self):
        """Test the main extract method for TXT files."""
        content = b"FNOL Document content"
        text, method = self.extractor.extract(content, "claim.txt")
        
        assert "FNOL Document content" in text
        assert method == "txt_direct"
