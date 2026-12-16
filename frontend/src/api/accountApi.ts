import secureApiClient from "./secureApiClient";

import type {
  AccountFilters,
  AccountListResponse,
  AccountSummary,
  AccountDetails,
  AccountLimit,
  AccountAccess,
} from "../types/account";


export async function getAccounts(
  filters: AccountFilters,
  signal?: AbortSignal
): Promise<AccountListResponse> {

  const response =
    await secureApiClient.get<AccountListResponse>(
      "/api/v1/accounts",
      {
        params: filters,
        signal,
      }
    );

  return response.data;
}


export async function getAccountSummary(
  signal?: AbortSignal
): Promise<AccountSummary> {

  const response =
    await secureApiClient.get<AccountSummary>(
      "/api/v1/accounts/summary",
      {
        signal,
      }
    );

  return response.data;
}


export async function getAccountDetails(
  accountId: number,
  signal?: AbortSignal
): Promise<AccountDetails> {

  const response =
    await secureApiClient.get<AccountDetails>(
      `/api/v1/accounts/${accountId}`,
      {
        signal,
      }
    );

  return response.data;
}


export async function getAccountLimits(
  accountId: number,
  signal?: AbortSignal
): Promise<AccountLimit> {

  const response =
    await secureApiClient.get<AccountLimit>(
      `/api/v1/accounts/${accountId}/limits`,
      {
        signal,
      }
    );

  return response.data;
}


export async function getAccountAccess(
  accountId: number,
  signal?: AbortSignal
): Promise<AccountAccess> {

  const response =
    await secureApiClient.get<AccountAccess>(
      `/api/v1/accounts/${accountId}/access`,
      {
        signal,
      }
    );

  return response.data;
}