import axios from 'axios';
import { ProcessingResponse, ClaimListItem } from '../types';

const API_BASE_URL = '/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Process an FNOL document and get extraction results.
 */
export async function processDocument(file: File): Promise<ProcessingResponse> {
  const formData = new FormData();
  formData.append('file', file);

  const response = await api.post<ProcessingResponse>('/claims/process', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });

  return response.data;
}

/**
 * Get list of all processed claims.
 */
export async function getClaims(params?: {
  skip?: number;
  limit?: number;
  route?: string;
  status?: string;
}): Promise<ClaimListItem[]> {
  const response = await api.get<ClaimListItem[]>('/claims', { params });
  return response.data;
}

/**
 * Get a specific claim by ID.
 */
export async function getClaim(claimId: string): Promise<ProcessingResponse> {
  const response = await api.get<ProcessingResponse>(`/claims/${claimId}`);
  return response.data;
}

/**
 * Update claim status.
 */
export async function updateClaimStatus(
  claimId: string,
  status: string
): Promise<{ message: string }> {
  const response = await api.patch<{ message: string }>(
    `/claims/${claimId}/status`,
    null,
    { params: { status } }
  );
  return response.data;
}

/**
 * Delete a claim.
 */
export async function deleteClaim(claimId: string): Promise<{ message: string }> {
  const response = await api.delete<{ message: string }>(`/claims/${claimId}`);
  return response.data;
}

export default api;
