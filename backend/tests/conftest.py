"""Test configuration and fixtures."""

import pytest
from datetime import date


@pytest.fixture
def sample_extracted_fields():
    """Create sample extracted fields for testing."""
    from app.models.claim import (
        ExtractedFields,
        PolicyInfo,
        IncidentInfo,
        InvolvedParty,
        AssetDetails,
        PartyRole,
    )
    
    return ExtractedFields(
        policy_info=PolicyInfo(
            policy_number="AUT-123456",
            policyholder_name="John Smith",
            effective_date_start=date(2025, 1, 1),
            effective_date_end=date(2026, 1, 1),
        ),
        incident_info=IncidentInfo(
            date=date(2025, 6, 15),
            time="14:30",
            location="123 Main Street, Springfield, IL",
            description="Rear-end collision at traffic light",
        ),
        involved_parties=[
            InvolvedParty(
                name="John Smith",
                role=PartyRole.CLAIMANT,
                contact_phone="555-123-4567",
                contact_email="john@example.com",
            )
        ],
        asset_details=AssetDetails(
            asset_type="vehicle",
            asset_id="1HGBH41JXMN109186",
            make="Honda",
            model="Accord",
            year=2023,
            estimated_damage=8500.0,
            damage_description="Rear bumper and trunk damage",
        ),
        claim_type="collision",
        attachments=["police_report.pdf"],
        initial_estimate=8500.0,
    )


@pytest.fixture
def incomplete_extracted_fields():
    """Create incomplete extracted fields for testing."""
    from app.models.claim import (
        ExtractedFields,
        PolicyInfo,
        IncidentInfo,
        AssetDetails,
    )
    
    return ExtractedFields(
        policy_info=PolicyInfo(
            policy_number=None,  # Missing
            policyholder_name="Jane Doe",
        ),
        incident_info=IncidentInfo(
            date=date(2025, 6, 15),
            location=None,  # Missing
            description="Vehicle damage",
        ),
        asset_details=AssetDetails(
            asset_type="vehicle",
            estimated_damage=None,  # Missing
        ),
        claim_type=None,  # Missing
    )


@pytest.fixture
def fraud_extracted_fields():
    """Create extracted fields with fraud indicators."""
    from app.models.claim import (
        ExtractedFields,
        PolicyInfo,
        IncidentInfo,
        InvolvedParty,
        AssetDetails,
        PartyRole,
    )
    
    return ExtractedFields(
        policy_info=PolicyInfo(
            policy_number="AUT-FRAUD-001",
            policyholder_name="Suspicious Person",
            effective_date_start=date(2025, 1, 1),
            effective_date_end=date(2026, 1, 1),
        ),
        incident_info=IncidentInfo(
            date=date(2025, 6, 15),
            time="23:00",
            location="Remote highway",
            description="This appears to be a staged accident with inconsistent damage patterns. The claim seems fraudulent.",
        ),
        involved_parties=[
            InvolvedParty(
                name="Suspicious Person",
                role=PartyRole.CLAIMANT,
            )
        ],
        asset_details=AssetDetails(
            asset_type="vehicle",
            estimated_damage=75000.0,
        ),
        claim_type="comprehensive",
        initial_estimate=75000.0,
    )


@pytest.fixture
def injury_extracted_fields():
    """Create extracted fields for an injury claim."""
    from app.models.claim import (
        ExtractedFields,
        PolicyInfo,
        IncidentInfo,
        InvolvedParty,
        AssetDetails,
        PartyRole,
    )
    
    return ExtractedFields(
        policy_info=PolicyInfo(
            policy_number="AUT-INJURY-001",
            policyholder_name="Emily Chen",
            effective_date_start=date(2025, 1, 1),
            effective_date_end=date(2026, 1, 1),
        ),
        incident_info=IncidentInfo(
            date=date(2025, 6, 15),
            time="08:30",
            location="Intersection, New York, NY",
            description="T-bone collision with injuries sustained",
        ),
        involved_parties=[
            InvolvedParty(
                name="Emily Chen",
                role=PartyRole.CLAIMANT,
                contact_phone="212-555-1234",
            )
        ],
        asset_details=AssetDetails(
            asset_type="vehicle",
            estimated_damage=45000.0,
        ),
        claim_type="injury",  # Injury claim
        initial_estimate=45000.0,
    )
