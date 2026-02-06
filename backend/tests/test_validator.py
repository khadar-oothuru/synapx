"""Tests for the validation service."""

import pytest
from app.services.validator import ClaimValidator


class TestClaimValidator:
    """Test cases for ClaimValidator."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.validator = ClaimValidator()
    
    def test_complete_fields_no_missing(self, sample_extracted_fields):
        """Test that complete fields return no missing fields."""
        missing, inconsistencies = self.validator.validate(sample_extracted_fields)
        assert len(missing) == 0
    
    def test_incomplete_fields_detected(self, incomplete_extracted_fields):
        """Test that missing mandatory fields are detected."""
        missing, inconsistencies = self.validator.validate(incomplete_extracted_fields)
        
        assert "Policy Number" in missing
        assert "Incident Location" in missing
        assert "Estimated Damage" in missing
        assert "Claim Type" in missing
    
    def test_missing_involved_parties(self, incomplete_extracted_fields):
        """Test that missing involved parties is detected."""
        missing, _ = self.validator.validate(incomplete_extracted_fields)
        assert any("Involved Parties" in m for m in missing)
    
    def test_completeness_score_complete(self, sample_extracted_fields):
        """Test completeness score for complete data."""
        score = self.validator.get_completeness_score(sample_extracted_fields)
        assert score == 100.0
    
    def test_completeness_score_incomplete(self, incomplete_extracted_fields):
        """Test completeness score for incomplete data."""
        score = self.validator.get_completeness_score(incomplete_extracted_fields)
        assert score < 100.0
        assert score > 0.0
