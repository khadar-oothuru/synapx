"""Pydantic models for insurance claims processing.

Avoid importing submodules at runtime to prevent circular import issues.
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.claim import (
        PolicyInfo,
        IncidentInfo,
        InvolvedParty,
        AssetDetails,
        ExtractedFields,
        ClaimDocument,
    )
    from app.models.routing import (
        RouteType,
        RoutingResult,
        ProcessingResponse,
    )

# Public API exported by this package
__all__ = [
    "PolicyInfo",
    "IncidentInfo",
    "InvolvedParty",
    "AssetDetails",
    "ExtractedFields",
    "ClaimDocument",
    "RouteType",
    "RoutingResult",
    "ProcessingResponse",
]
