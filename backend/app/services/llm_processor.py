"""
LLM-based field extraction service.
Uses Google Gemini models to extract structured data from raw text.
"""

import json
import logging
import asyncio
from typing import Optional
from datetime import datetime
import google.generativeai as genai
from app.config import get_settings
from app.models.claim import (
    ExtractedFields,
    PolicyInfo,
    IncidentInfo,
    InvolvedParty,
    AssetDetails,
    PartyRole,
)

logger = logging.getLogger(__name__)
settings = get_settings()


class LLMProcessor:
    """Extracts structured fields from raw document text using LLM."""
    
    def __init__(self):
        if settings.gemini_api_key:
            genai.configure(api_key=settings.gemini_api_key)
            self.model = genai.GenerativeModel(settings.gemini_model)
        else:
            self.model = None
    
    def _get_extraction_prompt(self, raw_text: str) -> str:
        """Generate the prompt for field extraction."""
        return f'''You are an insurance claims processing expert. Extract structured information from the following FNOL (First Notice of Loss) document.

DOCUMENT TEXT:
{raw_text}

Extract the following fields and return them as a JSON object:

{{
  "policy_info": {{
    "policy_number": "string or null",
    "policyholder_name": "string or null",
    "effective_date_start": "YYYY-MM-DD or null",
    "effective_date_end": "YYYY-MM-DD or null"
  }},
  "incident_info": {{
    "date": "YYYY-MM-DD or null",
    "time": "HH:MM or null",
    "location": "string or null",
    "description": "string or null"
  }},
  "involved_parties": [
    {{
      "name": "string or null",
      "role": "claimant|third_party|witness|policyholder",
      "contact_phone": "string or null",
      "contact_email": "string or null",
      "address": "string or null",
      "drivers_license": "string or null"
    }}
  ],
  "asset_details": {{
    "asset_type": "vehicle|property|other or null",
    "asset_id": "VIN or property ID or null",
    "make": "string or null",
    "model": "string or null", 
    "year": "number or null",
    "license_plate": "string or null",
    "estimated_damage": "number in USD or null",
    "damage_description": "string or null"
  }},
  "claim_type": "collision|comprehensive|liability|injury|theft|vandalism|property_damage|other or null",
  "attachments": ["list of referenced attachments/documents"],
  "initial_estimate": "number in USD or null"
}}

IMPORTANT RULES:
1. Extract ONLY information explicitly stated in the document
2. Use null for any field not found in the document
3. Parse dates into YYYY-MM-DD format
4. Parse monetary values as numbers without currency symbols
5. Identify the claim type based on the incident description
6. Include ALL involved parties (insured, claimant, third parties, witnesses)
7. Return ONLY the JSON object, no additional text

JSON:'''

    async def extract_fields(self, raw_text: str) -> ExtractedFields:
        """
        Extract structured fields from raw document text.
        
        Args:
            raw_text: Raw text extracted from the document
            
        Returns:
            ExtractedFields object with parsed data
        """
        if not self.model:
            logger.warning("Gemini model not configured, using fallback extraction")
            return self._fallback_extraction(raw_text)
        
        try:
            # Run Gemini in a thread pool since it's synchronous
            prompt = self._get_extraction_prompt(raw_text)
            
            # Use asyncio to run the synchronous Gemini call
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: self.model.generate_content(
                    prompt,
                    generation_config=genai.types.GenerationConfig(
                        temperature=0.1,
                        max_output_tokens=2000,
                    )
                )
            )
            
            # Parse the response
            content = response.text.strip()
            
            # Try to extract JSON from the response
            json_data = self._parse_json_response(content)
            
            return self._build_extracted_fields(json_data)
            
        except Exception as e:
            logger.error(f"LLM extraction failed: {e}")
            return self._fallback_extraction(raw_text)
    
    def _parse_json_response(self, content: str) -> dict:
        """Parse JSON from LLM response, handling various formats."""
        # Try direct parsing
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            pass
        
        # Try to find JSON in the response
        import re
        json_match = re.search(r'\{[\s\S]*\}', content)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass
        
        logger.warning("Could not parse JSON from LLM response")
        return {}
    
    def _build_extracted_fields(self, data: dict) -> ExtractedFields:
        """Build ExtractedFields object from parsed JSON data."""
        
        # Parse policy info
        policy_data = data.get("policy_info", {})
        policy_info = PolicyInfo(
            policy_number=policy_data.get("policy_number"),
            policyholder_name=policy_data.get("policyholder_name"),
            effective_date_start=self._parse_date(policy_data.get("effective_date_start")),
            effective_date_end=self._parse_date(policy_data.get("effective_date_end")),
        )
        
        # Parse incident info
        incident_data = data.get("incident_info", {})
        incident_info = IncidentInfo(
            date=self._parse_date(incident_data.get("date")),
            time=incident_data.get("time"),
            location=incident_data.get("location"),
            description=incident_data.get("description"),
        )
        
        # Parse involved parties
        parties_data = data.get("involved_parties", [])
        involved_parties = []
        for party in parties_data:
            if party and party.get("name"):
                role_str = party.get("role", "claimant").lower()
                try:
                    role = PartyRole(role_str)
                except ValueError:
                    role = PartyRole.CLAIMANT
                    
                involved_parties.append(InvolvedParty(
                    name=party.get("name"),
                    role=role,
                    contact_phone=party.get("contact_phone"),
                    contact_email=party.get("contact_email"),
                    address=party.get("address"),
                    drivers_license=party.get("drivers_license"),
                ))
        
        # Parse asset details
        asset_data = data.get("asset_details", {})
        asset_details = AssetDetails(
            asset_type=asset_data.get("asset_type"),
            asset_id=asset_data.get("asset_id"),
            make=asset_data.get("make"),
            model=asset_data.get("model"),
            year=self._parse_int(asset_data.get("year")),
            license_plate=asset_data.get("license_plate"),
            estimated_damage=self._parse_float(asset_data.get("estimated_damage")),
            damage_description=asset_data.get("damage_description"),
        )
        
        return ExtractedFields(
            policy_info=policy_info,
            incident_info=incident_info,
            involved_parties=involved_parties,
            asset_details=asset_details,
            claim_type=data.get("claim_type"),
            attachments=data.get("attachments", []),
            initial_estimate=self._parse_float(data.get("initial_estimate")),
        )
    
    def _parse_date(self, date_str: Optional[str]):
        """Parse a date string to date object."""
        if not date_str:
            return None
        try:
            return datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            # Try other common formats
            for fmt in ["%m/%d/%Y", "%d/%m/%Y", "%Y/%m/%d"]:
                try:
                    return datetime.strptime(date_str, fmt).date()
                except ValueError:
                    continue
            return None
    
    def _parse_float(self, value) -> Optional[float]:
        """Parse a value to float."""
        if value is None:
            return None
        try:
            if isinstance(value, str):
                # Remove currency symbols and commas
                value = value.replace("$", "").replace(",", "").strip()
            return float(value)
        except (ValueError, TypeError):
            return None
    
    def _parse_int(self, value) -> Optional[int]:
        """Parse a value to int."""
        if value is None:
            return None
        try:
            return int(value)
        except (ValueError, TypeError):
            return None
    
    def _fallback_extraction(self, raw_text: str) -> ExtractedFields:
        """
        Fallback extraction using regex patterns when LLM is unavailable.
        """
        import re
        
        # Simple regex patterns for common fields
        policy_match = re.search(r'policy\s*(?:number|#|no\.?)?\s*[:=]?\s*([A-Z0-9-]+)', raw_text, re.I)
        name_match = re.search(r'(?:insured|policyholder|name)\s*[:=]?\s*([A-Za-z\s]+?)(?:\n|,|$)', raw_text, re.I)
        date_match = re.search(r'(?:date of (?:loss|accident|incident))\s*[:=]?\s*(\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4})', raw_text, re.I)
        damage_match = re.search(r'(?:estimated|damage|estimate)\s*[:=]?\s*\$?([\d,]+(?:\.\d{2})?)', raw_text, re.I)
        
        policy_info = PolicyInfo(
            policy_number=policy_match.group(1) if policy_match else None,
            policyholder_name=name_match.group(1).strip() if name_match else None,
        )
        
        incident_info = IncidentInfo(
            date=self._parse_date(date_match.group(1)) if date_match else None,
            description=raw_text[:500] if len(raw_text) > 10 else None,
        )
        
        asset_details = AssetDetails(
            estimated_damage=self._parse_float(damage_match.group(1)) if damage_match else None,
        )
        
        return ExtractedFields(
            policy_info=policy_info,
            incident_info=incident_info,
            asset_details=asset_details,
        )
