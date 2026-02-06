"""
Claim validation service.
Checks for missing mandatory fields and data inconsistencies.
"""

import logging
from typing import List, Tuple
from app.models.claim import ExtractedFields

logger = logging.getLogger(__name__)


class ClaimValidator:
    """Validates extracted claim fields for completeness and consistency."""
    
    # Mandatory fields that must be present for claim processing
    MANDATORY_FIELDS = [
        ("policy_info.policy_number", "Policy Number"),
        ("policy_info.policyholder_name", "Policyholder Name"),
        ("incident_info.date", "Incident Date"),
        ("incident_info.location", "Incident Location"),
        ("incident_info.description", "Incident Description"),
        ("asset_details.asset_type", "Asset Type"),
        ("asset_details.estimated_damage", "Estimated Damage"),
        ("claim_type", "Claim Type"),
    ]
    
    # Fields that should have consistent values
    CONSISTENCY_CHECKS = [
        ("effective_dates", "Policy effective dates should be in chronological order"),
        ("damage_estimate", "Damage estimate should match initial estimate"),
        ("incident_date", "Incident date should be within policy effective period"),
    ]
    
    def validate(self, fields: ExtractedFields) -> Tuple[List[str], List[str]]:
        """
        Validate extracted fields.
        
        Args:
            fields: ExtractedFields object to validate
            
        Returns:
            Tuple of (missing_fields, inconsistencies)
        """
        missing = self._check_mandatory_fields(fields)
        inconsistencies = self._check_consistency(fields)
        
        return missing, inconsistencies
    
    def _check_mandatory_fields(self, fields: ExtractedFields) -> List[str]:
        """Check for missing mandatory fields."""
        missing = []
        
        for field_path, field_name in self.MANDATORY_FIELDS:
            value = self._get_nested_value(fields, field_path)
            if value is None or (isinstance(value, str) and not value.strip()):
                missing.append(field_name)
        
        # Check if at least one involved party exists
        if not fields.involved_parties:
            missing.append("Involved Parties (at least one required)")
        
        return missing
    
    def _get_nested_value(self, obj, path: str):
        """Get a nested attribute value using dot notation."""
        parts = path.split(".")
        value = obj
        
        for part in parts:
            if hasattr(value, part):
                value = getattr(value, part)
            elif isinstance(value, dict) and part in value:
                value = value[part]
            else:
                return None
        
        return value
    
    def _check_consistency(self, fields: ExtractedFields) -> List[str]:
        """Check for data inconsistencies."""
        inconsistencies = []
        
        # Check policy dates
        if (fields.policy_info.effective_date_start and 
            fields.policy_info.effective_date_end):
            if fields.policy_info.effective_date_start > fields.policy_info.effective_date_end:
                inconsistencies.append(
                    "Policy start date is after end date"
                )
        
        # Check incident date is within policy period
        if (fields.incident_info.date and 
            fields.policy_info.effective_date_start and 
            fields.policy_info.effective_date_end):
            if not (fields.policy_info.effective_date_start <= 
                    fields.incident_info.date <= 
                    fields.policy_info.effective_date_end):
                inconsistencies.append(
                    "Incident date is outside policy effective period"
                )
        
        # Check damage estimates match
        if (fields.initial_estimate is not None and 
            fields.asset_details.estimated_damage is not None):
            # Allow 10% variance
            if abs(fields.initial_estimate - fields.asset_details.estimated_damage) > \
               (fields.initial_estimate * 0.1):
                inconsistencies.append(
                    "Initial estimate and asset damage estimate differ significantly"
                )
        
        # Check for negative damage values
        if fields.asset_details.estimated_damage is not None:
            if fields.asset_details.estimated_damage < 0:
                inconsistencies.append(
                    "Estimated damage cannot be negative"
                )
        
        return inconsistencies
    
    def get_completeness_score(self, fields: ExtractedFields) -> float:
        """
        Calculate a completeness score (0-100) for the extracted fields.
        
        Args:
            fields: ExtractedFields object
            
        Returns:
            Completeness percentage
        """
        total_fields = len(self.MANDATORY_FIELDS) + 1  # +1 for involved parties
        missing, _ = self.validate(fields)
        filled = total_fields - len(missing)
        
        return (filled / total_fields) * 100
