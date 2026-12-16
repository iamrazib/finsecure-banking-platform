import secureApiClient from "./secureApiClient";

import type {
  Beneficiary,
  BeneficiaryFilters,
  BeneficiaryListResponse,
  BeneficiarySummary,
  BeneficiaryCreateRequest,
  BeneficiaryAction,
  BeneficiaryOperation,
} from "../types/beneficiary";


const BASE_URL = "/api/v1/beneficiaries";


export async function getBeneficiaries(
  filters: BeneficiaryFilters,
  signal?: AbortSignal
): Promise<BeneficiaryListResponse> {

  const response =
    await secureApiClient.get<BeneficiaryListResponse>(
      BASE_URL,
      {
        params: filters,
        signal,
      }
    );

  return response.data;
}


export async function getBeneficiarySummary(
  signal?: AbortSignal
): Promise<BeneficiarySummary> {

  const response =
    await secureApiClient.get<BeneficiarySummary>(
      `${BASE_URL}/summary`,
      { signal }
    );

  return response.data;
}


export async function getPendingBeneficiaries(
  page: number,
  pageSize: number,
  signal?: AbortSignal
): Promise<BeneficiaryListResponse> {

  const response =
    await secureApiClient.get<BeneficiaryListResponse>(
      `${BASE_URL}/pending`,
      {
        params: {
          page,
          page_size: pageSize,
        },
        signal,
      }
    );

  return response.data;
}


export async function getBeneficiaryDetails(
  beneficiaryId: number,
  signal?: AbortSignal
): Promise<Beneficiary> {

  const response =
    await secureApiClient.get<Beneficiary>(
      `${BASE_URL}/${beneficiaryId}`,
      { signal }
    );

  return response.data;
}


export async function getBeneficiaryHistory(
  beneficiaryId: number,
  signal?: AbortSignal
): Promise<BeneficiaryAction[]> {

  const response =
    await secureApiClient.get<BeneficiaryAction[]>(
      `${BASE_URL}/${beneficiaryId}/history`,
      { signal }
    );

  return response.data;
}


export async function createBeneficiary(
  request: BeneficiaryCreateRequest
): Promise<Beneficiary> {

  const response =
    await secureApiClient.post<Beneficiary>(
      BASE_URL,
      request
    );

  return response.data;
}


export async function reviewBeneficiary(
  beneficiaryId: number,
  operation: BeneficiaryOperation,
  remarks: string
): Promise<Beneficiary> {

  const response =
    await secureApiClient.post<Beneficiary>(
      `${BASE_URL}/${beneficiaryId}/${operation}`,
      { remarks }
    );

  return response.data;
}