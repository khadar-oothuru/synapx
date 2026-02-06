/**
 * TypeScript interfaces for claim data.
 * Mirrors the backend Pydantic models.
 */

export interface PolicyInfo {
  policyNumber: string | null;
  policyholderName: string | null;
  effectiveDateStart: string | null;
  effectiveDateEnd: string | null;
}

export interface IncidentInfo {
  date: string | null;
  time: string | null;
  location: string | null;
  description: string | null;
}

export interface InvolvedParty {
  name: string | null;
  role: 'claimant' | 'third_party' | 'witness' | 'policyholder';
  contactPhone: string | null;
  contactEmail: string | null;
  address: string | null;
}

export interface AssetDetails {
  assetType: string | null;
  assetId: string | null;
  make: string | null;
  model: string | null;
  year: number | null;
  estimatedDamage: number | null;
  damageDescription: string | null;
}

export interface ExtractedFields {
  policyInfo: PolicyInfo;
  incidentInfo: IncidentInfo;
  involvedParties: InvolvedParty[];
  assetDetails: AssetDetails;
  claimType: string | null;
  attachments: string[];
  initialEstimate: number | null;
}

export interface ProcessingResponse {
  extractedFields: ExtractedFields;
  missingFields: string[];
  recommendedRoute: RouteType;
  reasoning: string;
  claimId: string;
  flags: string[];
  priority: number;
  completenessScore: number;
}

export type RouteType = 
  | 'fast_track'
  | 'manual_review'
  | 'investigation'
  | 'specialist_queue'
  | 'standard_processing';

export interface ClaimListItem {
  claim_id: string;
  policy_number: string | null;
  policyholder_name: string | null;
  incident_date: string | null;
  claim_type: string | null;
  recommended_route: string;
  status: string;
  created_at: string;
}

export interface RouteInfo {
  name: string;
  color: string;
  bgColor: string;
  textColor: string;
  icon: string;
  description: string;
}
