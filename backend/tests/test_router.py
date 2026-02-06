"""Tests for the routing service."""

import pytest
from app.services.router import ClaimRouter
from app.models.routing import RouteType


class TestClaimRouter:
    """Test cases for ClaimRouter."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.router = ClaimRouter()
    
    def test_fast_track_routing(self, sample_extracted_fields):
        """Test that low-value complete claims are fast-tracked."""
        result = self.router.determine_route(sample_extracted_fields, [], [])
        
        assert result.route == RouteType.FAST_TRACK
        assert "fast-track" in result.reasoning.lower()
        assert "low_value" in result.flags
    
    def test_manual_review_routing(self, incomplete_extracted_fields):
        """Test that claims with missing fields go to manual review."""
        missing_fields = ["Policy Number", "Incident Location"]
        result = self.router.determine_route(incomplete_extracted_fields, missing_fields, [])
        
        assert result.route == RouteType.MANUAL_REVIEW
        assert "incomplete_data" in result.flags
    
    def test_investigation_routing(self, fraud_extracted_fields):
        """Test that claims with fraud keywords go to investigation."""
        result = self.router.determine_route(fraud_extracted_fields, [], [])
        
        assert result.route == RouteType.INVESTIGATION
        assert "fraud_alert" in result.flags
        assert result.priority == 1  # Highest priority
    
    def test_specialist_queue_routing(self, injury_extracted_fields):
        """Test that injury claims go to specialist queue."""
        result = self.router.determine_route(injury_extracted_fields, [], [])
        
        assert result.route == RouteType.SPECIALIST_QUEUE
        assert "injury_claim" in result.flags
    
    def test_fraud_keywords_detection(self, fraud_extracted_fields):
        """Test fraud keyword detection."""
        found = self.router._check_fraud_indicators(fraud_extracted_fields)
        
        assert "staged" in found
        assert "inconsistent" in found
        assert "fraudulent" in found
    
    def test_injury_claim_detection(self, injury_extracted_fields):
        """Test injury claim detection."""
        is_injury = self.router._is_injury_claim(injury_extracted_fields)
        assert is_injury is True
    
    def test_non_injury_claim(self, sample_extracted_fields):
        """Test non-injury claims are not flagged as injury."""
        is_injury = self.router._is_injury_claim(sample_extracted_fields)
        assert is_injury is False
    
    def test_damage_threshold(self, sample_extracted_fields):
        """Test damage threshold logic."""
        sample_extracted_fields.asset_details.estimated_damage = 30000.0
        sample_extracted_fields.initial_estimate = 30000.0
        
        result = self.router.determine_route(sample_extracted_fields, [], [])
        
        # Should NOT be fast-track since damage > 25000
        assert result.route == RouteType.STANDARD_PROCESSING
    
    def test_missing_fields_priority_over_fraud(self, fraud_extracted_fields):
        """Test that missing fields take priority over fraud detection."""
        missing_fields = ["Policy Number"]
        result = self.router.determine_route(fraud_extracted_fields, missing_fields, [])
        
        # Missing fields should trigger manual review first
        assert result.route == RouteType.MANUAL_REVIEW
