"""
Pydantic models for claim routing decisions.
"""

from enum import Enum
from pydantic import BaseModel, Field
from typing import Optional
from app.models.claim import ExtractedFields


class RouteType(str, Enum):
    """Available routing destinations for claims."""
    FAST_TRACK = "fast_track"
    MANUAL_REVIEW = "manual_review"
    INVESTIGATION = "investigation"
    SPECIALIST_QUEUE = "specialist_queue"
    STANDARD_PROCESSING = "standard_processing"


class RoutingResult(BaseModel):
    """Result of the routing decision process."""
    route: RouteType = Field(..., description="Recommended processing route")
    reasoning: str = Field(..., description="Explanation for the routing decision")
    flags: list[str] = Field(default_factory=list, description="Any flags raised during routing")
    priority: int = Field(default=5, description="Priority level 1-10 (1 = highest)")


class ProcessingResponse(BaseModel):
    """Complete response for claim processing API."""
    extracted_fields: dict = Field(..., alias="extractedFields")
    missing_fields: list[str] = Field(default_factory=list, alias="missingFields")
    recommended_route: str = Field(..., alias="recommendedRoute")
    reasoning: str
    claim_id: Optional[str] = Field(None, alias="claimId")
    
    class Config:
        populate_by_name = True


class ClaimListItem(BaseModel):
    """Summary item for claim listing."""
    claim_id: str
    policy_number: Optional[str]
    policyholder_name: Optional[str]
    incident_date: Optional[str]
    claim_type: Optional[str]
    recommended_route: str
    status: str
    created_at: str
