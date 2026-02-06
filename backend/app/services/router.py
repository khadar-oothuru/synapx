"""
Claim routing rules engine.
Determines the appropriate processing queue based on claim characteristics.
"""

import re
import logging
from typing import List, Tuple
from app.models.claim import ExtractedFields
from app.models.routing import RouteType, RoutingResult
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class ClaimRouter:
    """Routes claims to appropriate processing queues based on business rules."""
    
    # Keywords that trigger fraud investigation
    FRAUD_KEYWORDS = [
        "fraud", "fraudulent", "inconsistent", "staged", "suspicious",
        "falsified", "fabricated", "misrepresentation", "fake", "forged"
    ]
    
    # Claim types that require specialist handling
    SPECIALIST_CLAIM_TYPES = ["injury", "bodily_injury", "personal_injury"]
    
    def __init__(self):
        self.damage_threshold = settings.damage_threshold  # Default: 25000
    
    def determine_route(
        self, 
        fields: ExtractedFields, 
        missing_fields: List[str],
        inconsistencies: List[str] = None
    ) -> RoutingResult:
        """
        Determine the appropriate route for a claim.
        
        Routing rules (in priority order):
        1. Missing mandatory fields → Manual Review
        2. Fraud keywords in description → Investigation
        3. Claim type is injury → Specialist Queue
        4. Estimated damage < threshold → Fast Track
        5. Default → Standard Processing
        
        Args:
            fields: Extracted claim fields
            missing_fields: List of missing mandatory fields
            inconsistencies: List of data inconsistencies
            
        Returns:
            RoutingResult with route, reasoning, and flags
        """
        flags = []
        reasons = []
        
        # Rule 1: Check for missing mandatory fields
        if missing_fields:
            reasons.append(
                f"Missing mandatory fields: {', '.join(missing_fields)}"
            )
            flags.append("incomplete_data")
            
            return RoutingResult(
                route=RouteType.MANUAL_REVIEW,
                reasoning=f"Claim requires manual review. {reasons[0]}. "
                         f"Please complete all required fields before processing.",
                flags=flags,
                priority=3
            )
        
        # Rule 2: Check for fraud indicators
        fraud_found = self._check_fraud_indicators(fields)
        if fraud_found:
            reasons.append(
                f"Potential fraud indicators detected: {', '.join(fraud_found)}"
            )
            flags.append("fraud_alert")
            
            return RoutingResult(
                route=RouteType.INVESTIGATION,
                reasoning=f"Claim flagged for investigation. {reasons[0]}. "
                         f"Special Investigation Unit (SIU) review required.",
                flags=flags,
                priority=1  # Highest priority
            )
        
        # Rule 3: Check for injury claims
        if self._is_injury_claim(fields):
            reasons.append(
                f"Claim type '{fields.claim_type}' requires specialist handling"
            )
            flags.append("injury_claim")
            
            return RoutingResult(
                route=RouteType.SPECIALIST_QUEUE,
                reasoning=f"Claim routed to specialist queue. {reasons[0]}. "
                         f"Bodily injury claims require adjuster with specialized training.",
                flags=flags,
                priority=2
            )
        
        # Rule 4: Check damage threshold for fast-track
        estimated_damage = self._get_damage_estimate(fields)
        if estimated_damage is not None and estimated_damage < self.damage_threshold:
            reasons.append(
                f"Estimated damage (${estimated_damage:,.2f}) is below "
                f"fast-track threshold (${self.damage_threshold:,.2f})"
            )
            flags.append("low_value")
            
            return RoutingResult(
                route=RouteType.FAST_TRACK,
                reasoning=f"Claim eligible for fast-track processing. {reasons[0]}. "
                         f"All mandatory fields present with no flags.",
                flags=flags,
                priority=5
            )
        
        # Rule 5: Add inconsistency flags if present
        if inconsistencies:
            for inc in inconsistencies:
                flags.append(f"inconsistency:{inc}")
            reasons.append(f"Data inconsistencies noted: {', '.join(inconsistencies)}")
        
        # Default: Standard processing
        damage_info = f"${estimated_damage:,.2f}" if estimated_damage else "not specified"
        return RoutingResult(
            route=RouteType.STANDARD_PROCESSING,
            reasoning=f"Claim routed for standard processing. "
                     f"Estimated damage: {damage_info}. "
                     f"All mandatory fields present, no fraud indicators detected.",
            flags=flags,
            priority=4
        )
    
    def _check_fraud_indicators(self, fields: ExtractedFields) -> List[str]:
        """Check for fraud keywords in claim description and other text fields."""
        found_keywords = []
        
        # Fields to check for fraud keywords
        text_to_check = []
        
        if fields.incident_info.description:
            text_to_check.append(fields.incident_info.description)
        
        if fields.asset_details.damage_description:
            text_to_check.append(fields.asset_details.damage_description)
        
        # Convert to lowercase and check for keywords
        combined_text = " ".join(text_to_check).lower()
        
        for keyword in self.FRAUD_KEYWORDS:
            if re.search(r'\b' + keyword + r'\b', combined_text, re.IGNORECASE):
                found_keywords.append(keyword)
        
        return found_keywords
    
    def _is_injury_claim(self, fields: ExtractedFields) -> bool:
        """Check if the claim involves bodily injury."""
        if not fields.claim_type:
            return False
        
        claim_type_lower = fields.claim_type.lower()
        
        for specialist_type in self.SPECIALIST_CLAIM_TYPES:
            if specialist_type in claim_type_lower:
                return True
        
        return False
    
    def _get_damage_estimate(self, fields: ExtractedFields) -> float | None:
        """Get the damage estimate from available fields."""
        # Prefer initial estimate, fall back to asset estimated damage
        if fields.initial_estimate is not None:
            return fields.initial_estimate
        
        if fields.asset_details.estimated_damage is not None:
            return fields.asset_details.estimated_damage
        
        return None
    
    def get_route_display_info(self, route: RouteType) -> dict:
        """Get display information for a route."""
        route_info = {
            RouteType.FAST_TRACK: {
                "name": "Fast Track",
                "color": "green",
                "icon": "⚡",
                "description": "Expedited processing for low-value claims",
                "sla_hours": 24
            },
            RouteType.MANUAL_REVIEW: {
                "name": "Manual Review",
                "color": "yellow",
                "icon": "👁️",
                "description": "Requires human review to complete missing information",
                "sla_hours": 72
            },
            RouteType.INVESTIGATION: {
                "name": "Investigation",
                "color": "red",
                "icon": "🔍",
                "description": "Flagged for Special Investigation Unit review",
                "sla_hours": 168
            },
            RouteType.SPECIALIST_QUEUE: {
                "name": "Specialist Queue",
                "color": "blue",
                "icon": "👨‍⚕️",
                "description": "Routed to specialized claims adjuster",
                "sla_hours": 48
            },
            RouteType.STANDARD_PROCESSING: {
                "name": "Standard Processing",
                "color": "gray",
                "icon": "📋",
                "description": "Normal claims processing workflow",
                "sla_hours": 72
            }
        }
        return route_info.get(route, route_info[RouteType.STANDARD_PROCESSING])
