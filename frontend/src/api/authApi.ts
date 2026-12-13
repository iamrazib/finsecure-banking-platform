import axiosClient from "./axiosClient";

import type {
  AuthUser,
  LoginRequest,
  LoginResponse,
  LogoutResponse,
  RefreshResponse,
} from "../types/auth";


export async function loginApi(
  credentials: LoginRequest
): Promise<LoginResponse> {

  const response =
    await axiosClient.post<LoginResponse>(
      "/api/v1/auth/login",
      credentials
    );

  return response.data;
}


let refreshPromise: Promise<RefreshResponse> | null = null;


export function refreshApi(): Promise<RefreshResponse> {

  if (!refreshPromise) {

    refreshPromise = axiosClient
      .post<RefreshResponse>("/api/v1/auth/refresh")

      .then((response) => response.data)

      .finally(() => {
        refreshPromise = null;
      });
  }

  return refreshPromise;
}


export async function getProfileApi(
  accessToken: string
): Promise<AuthUser> {

  const response = await axiosClient.get<AuthUser>(
    "/api/v1/auth/me",
    {
      headers: {
        Authorization: `Bearer ${accessToken}`,
      },
    }
  );

  return response.data;
}


export async function logoutApi(): Promise<LogoutResponse> {

  const response =
    await axiosClient.post<LogoutResponse>(
      "/api/v1/auth/logout"
    );

  return response.data;
}