"""
Claims processing API endpoints.
Handles FNOL document upload, extraction, validation, and routing.
"""

import uuid
import logging
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from fastapi.responses import JSONResponse

from app.services.extractor import DocumentExtractor
from app.services.llm_processor import LLMProcessor
from app.services.validator import ClaimValidator
from app.services.router import ClaimRouter
from app.models.claim import ClaimDocument, ExtractedFields
from app.models.routing import ProcessingResponse, ClaimListItem
from app.database import get_claims_collection

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/claims", tags=["claims"])

# Initialize services
extractor = DocumentExtractor()
llm_processor = LLMProcessor()
validator = ClaimValidator()
claim_router = ClaimRouter()


@router.post("/process", response_model=dict)
async def process_claim(file: UploadFile = File(...)):
    """
    Process an FNOL document and return extracted fields with routing decision.
    
    Accepts PDF or TXT files containing First Notice of Loss information.
    Returns structured extracted data, missing fields, and routing recommendation.
    """
    # Validate file type
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")
    
    try:
        file_type = extractor.detect_file_type(file.filename)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    # Read file content
    try:
        file_bytes = await file.read()
    except Exception as e:
        logger.error(f"Failed to read file: {e}")
        raise HTTPException(status_code=400, detail="Failed to read uploaded file")
    
    if len(file_bytes) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")
    
    # Extract text from document
    try:
        raw_text, extraction_method = extractor.extract(file_bytes, file.filename)
        logger.info(f"Extracted text using {extraction_method}: {len(raw_text)} chars")
    except Exception as e:
        logger.error(f"Extraction failed: {e}")
        raise HTTPException(status_code=422, detail=f"Failed to extract content: {str(e)}")
    
    if not raw_text or len(raw_text.strip()) < 10:
        raise HTTPException(
            status_code=422, 
            detail="Could not extract meaningful text from document"
        )
    
    # Extract structured fields using LLM
    try:
        extracted_fields = await llm_processor.extract_fields(raw_text)
    except Exception as e:
        logger.error(f"LLM extraction failed: {e}")
        raise HTTPException(status_code=500, detail="Failed to extract fields from document")
    
    # Validate extracted fields
    missing_fields, inconsistencies = validator.validate(extracted_fields)
    
    # Determine routing
    routing_result = claim_router.determine_route(
        extracted_fields, 
        missing_fields, 
        inconsistencies
    )
    
    # Generate claim ID
    claim_id = str(uuid.uuid4())[:8].upper()
    
    # Store in database
    try:
        claim_doc = ClaimDocument(
            claim_id=claim_id,
            extracted_fields=extracted_fields,
            missing_fields=missing_fields,
            recommended_route=routing_result.route.value,
            reasoning=routing_result.reasoning,
            source_filename=file.filename,
            raw_text=raw_text,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            status="pending"
        )
        
        claims_collection = get_claims_collection()
        await claims_collection.insert_one(claim_doc.model_dump())
        logger.info(f"Stored claim {claim_id} in database")
    except Exception as e:
        logger.warning(f"Failed to store claim in database: {e}")
        # Continue even if storage fails
    
    # Build response matching required format
    response = {
        "extractedFields": extracted_fields.to_api_response(),
        "missingFields": missing_fields,
        "recommendedRoute": routing_result.route.value,
        "reasoning": routing_result.reasoning,
        "claimId": claim_id,
        "flags": routing_result.flags,
        "priority": routing_result.priority,
        "completenessScore": validator.get_completeness_score(extracted_fields),
    }
    
    return response


@router.get("", response_model=List[ClaimListItem])
async def list_claims(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    route: Optional[str] = Query(None, description="Filter by route type"),
    status: Optional[str] = Query(None, description="Filter by status")
):
    """
    List all processed claims with pagination and filtering.
    """
    try:
        claims_collection = get_claims_collection()
        
        # Build filter
        filter_query = {}
        if route:
            filter_query["recommended_route"] = route
        if status:
            filter_query["status"] = status
        
        # Query database
        cursor = claims_collection.find(filter_query).skip(skip).limit(limit).sort("created_at", -1)
        claims = await cursor.to_list(length=limit)
        
        # Transform to list items
        result = []
        for claim in claims:
            extracted = claim.get("extracted_fields", {})
            policy_info = extracted.get("policy_info", {})
            incident_info = extracted.get("incident_info", {})
            
            result.append(ClaimListItem(
                claim_id=claim.get("claim_id", ""),
                policy_number=policy_info.get("policy_number"),
                policyholder_name=policy_info.get("policyholder_name"),
                incident_date=str(incident_info.get("date")) if incident_info.get("date") else None,
                claim_type=extracted.get("claim_type"),
                recommended_route=claim.get("recommended_route", ""),
                status=claim.get("status", "pending"),
                created_at=str(claim.get("created_at", "")),
            ))
        
        return result
    except Exception as e:
        logger.error(f"Failed to list claims: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve claims")


@router.get("/{claim_id}")
async def get_claim(claim_id: str):
    """
    Get a specific claim by ID.
    """
    try:
        claims_collection = get_claims_collection()
        claim = await claims_collection.find_one({"claim_id": claim_id})
        
        if not claim:
            raise HTTPException(status_code=404, detail=f"Claim {claim_id} not found")
        
        # Remove MongoDB _id field
        claim.pop("_id", None)
        
        return claim
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get claim {claim_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve claim")


@router.patch("/{claim_id}/status")
async def update_claim_status(claim_id: str, status: str):
    """
    Update the status of a claim.
    """
    valid_statuses = ["pending", "in_review", "approved", "denied", "closed"]
    if status not in valid_statuses:
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
        )
    
    try:
        claims_collection = get_claims_collection()
        result = await claims_collection.update_one(
            {"claim_id": claim_id},
            {"$set": {"status": status, "updated_at": datetime.utcnow()}}
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail=f"Claim {claim_id} not found")
        
        return {"message": f"Claim {claim_id} status updated to {status}"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update claim {claim_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to update claim")


@router.delete("/{claim_id}")
async def delete_claim(claim_id: str):
    """
    Delete a claim by ID.
    """
    try:
        claims_collection = get_claims_collection()
        result = await claims_collection.delete_one({"claim_id": claim_id})
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail=f"Claim {claim_id} not found")
        
        return {"message": f"Claim {claim_id} deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete claim {claim_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete claim")


@router.get("/{claim_id}/raw-text")
async def get_claim_raw_text(claim_id: str):
    """
    Get the raw extracted text for a claim.
    """
    try:
        claims_collection = get_claims_collection()
        claim = await claims_collection.find_one(
            {"claim_id": claim_id},
            {"raw_text": 1, "source_filename": 1}
        )
        
        if not claim:
            raise HTTPException(status_code=404, detail=f"Claim {claim_id} not found")
        
        return {
            "claim_id": claim_id,
            "source_filename": claim.get("source_filename"),
            "raw_text": claim.get("raw_text", "")
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get raw text for claim {claim_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve raw text")
