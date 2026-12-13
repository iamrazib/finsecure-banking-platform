import secureApiClient from "./secureApiClient";

import type { AuthUser } from "../types/auth";


export async function getCurrentProfile():

  Promise<AuthUser> {

  const response =
    await secureApiClient.get<AuthUser>(

      "/api/v1/auth/me"

    );


  return response.data;
}


export interface PermissionResponse {

  username: string;

  roles: string[];

  permissions: string[];
}


export async function getCurrentPermissions():

  Promise<PermissionResponse> {

  const response =
    await secureApiClient.get<PermissionResponse>(

      "/api/v1/auth/permissions"

    );


  return response.data;
}