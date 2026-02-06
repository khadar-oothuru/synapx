"""
Pydantic models for FNOL claim data extraction.
Matches the required fields from the assessment brief.
"""

from __future__ import annotations

from datetime import date as Date, time, datetime
from typing import Optional
from pydantic import BaseModel, Field
from enum import Enum


class ClaimType(str, Enum):
    """Types of insurance claims."""
    COLLISION = "collision"
    COMPREHENSIVE = "comprehensive"
    LIABILITY = "liability"
    INJURY = "injury"
    THEFT = "theft"
    VANDALISM = "vandalism"
    PROPERTY_DAMAGE = "property_damage"
    OTHER = "other"


class PartyRole(str, Enum):
    """Role of an involved party."""
    CLAIMANT = "claimant"
    THIRD_PARTY = "third_party"
    WITNESS = "witness"
    POLICYHOLDER = "policyholder"


class PolicyInfo(BaseModel):
    """Policy information extracted from FNOL."""
    policy_number: Optional[str] = Field(None, description="Insurance policy number")
    policyholder_name: Optional[str] = Field(None, description="Name of the policyholder")
    effective_date_start: Optional[Date] = Field(None, description="Policy start date")
    effective_date_end: Optional[Date] = Field(None, description="Policy end date")


class IncidentInfo(BaseModel):
    """Incident/accident information from FNOL."""
    date: Optional[Date] = Field(None, description="Date of the incident")
    time: Optional[str] = Field(None, description="Time of the incident (HH:MM format)")
    location: Optional[str] = Field(None, description="Location where incident occurred")
    description: Optional[str] = Field(None, description="Detailed description of what happened")


class InvolvedParty(BaseModel):
    """Information about an involved party (claimant, third party, etc.)."""
    name: Optional[str] = Field(None, description="Full name of the party")
    role: PartyRole = Field(PartyRole.CLAIMANT, description="Role in the claim")
    contact_phone: Optional[str] = Field(None, description="Phone number")
    contact_email: Optional[str] = Field(None, description="Email address")
    address: Optional[str] = Field(None, description="Mailing address")
    drivers_license: Optional[str] = Field(None, description="Driver's license number")


class AssetDetails(BaseModel):
    """Details about the insured asset."""
    asset_type: Optional[str] = Field(None, description="Type of asset (vehicle, property, etc.)")
    asset_id: Optional[str] = Field(None, description="Asset identifier (VIN, property ID)")
    make: Optional[str] = Field(None, description="Vehicle make")
    model: Optional[str] = Field(None, description="Vehicle model")
    year: Optional[int] = Field(None, description="Vehicle year")
    license_plate: Optional[str] = Field(None, description="License plate number")
    estimated_damage: Optional[float] = Field(None, description="Estimated damage amount in USD")
    damage_description: Optional[str] = Field(None, description="Description of the damage")


class ExtractedFields(BaseModel):
    """All fields extracted from an FNOL document."""
    policy_info: PolicyInfo = Field(default_factory=PolicyInfo)
    incident_info: IncidentInfo = Field(default_factory=IncidentInfo)
    involved_parties: list[InvolvedParty] = Field(default_factory=list)
    asset_details: AssetDetails = Field(default_factory=AssetDetails)
    claim_type: Optional[str] = Field(None, description="Type of claim")
    attachments: list[str] = Field(default_factory=list, description="List of attachments")
    initial_estimate: Optional[float] = Field(None, description="Initial damage estimate")
    
    def to_api_response(self) -> dict:
        """Convert to the API response format."""
        return {
            "policyInfo": {
                "policyNumber": self.policy_info.policy_number,
                "policyholderName": self.policy_info.policyholder_name,
                "effectiveDateStart": str(self.policy_info.effective_date_start) if self.policy_info.effective_date_start else None,
                "effectiveDateEnd": str(self.policy_info.effective_date_end) if self.policy_info.effective_date_end else None,
            },
            "incidentInfo": {
                "date": str(self.incident_info.date) if self.incident_info.date else None,
                "time": self.incident_info.time,
                "location": self.incident_info.location,
                "description": self.incident_info.description,
            },
            "involvedParties": [
                {
                    "name": p.name,
                    "role": p.role.value if isinstance(p.role, PartyRole) else p.role,
                    "contactPhone": p.contact_phone,
                    "contactEmail": p.contact_email,
                    "address": p.address,
                }
                for p in self.involved_parties
            ],
            "assetDetails": {
                "assetType": self.asset_details.asset_type,
                "assetId": self.asset_details.asset_id,
                "make": self.asset_details.make,
                "model": self.asset_details.model,
                "year": self.asset_details.year,
                "estimatedDamage": self.asset_details.estimated_damage,
                "damageDescription": self.asset_details.damage_description,
            },
            "claimType": self.claim_type,
            "attachments": self.attachments,
            "initialEstimate": self.initial_estimate or self.asset_details.estimated_damage,
        }


class ClaimDocument(BaseModel):
    """A complete claim document stored in the database."""
    claim_id: str = Field(..., description="Unique claim identifier")
    extracted_fields: ExtractedFields
    missing_fields: list[str] = Field(default_factory=list)
    recommended_route: str = Field(..., description="Recommended processing route")
    reasoning: str = Field(..., description="Explanation for routing decision")
    source_filename: str = Field(..., description="Original uploaded filename")
    raw_text: Optional[str] = Field(None, description="Raw extracted text")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    status: str = Field("pending", description="Claim processing status")
