import {
  useEffect,
  useState,
} from "react";

import type { ReactNode } from "react";

import { AuthContext } from "./authContext";

import {
  loginApi,
  refreshApi,
  getProfileApi,
  logoutApi,
} from "../api/authApi";

import type {
  AuthUser,
  LoginRequest,
} from "../types/auth";


interface AuthProviderProps {
  children: ReactNode;
}


export default function AuthProvider({
  children,
}: AuthProviderProps) {

  const [user, setUser] =
    useState<AuthUser | null>(null);

  const [accessToken, setAccessToken] =
    useState<string | null>(null);

  const [isInitializing, setIsInitializing] =
    useState(true);


  // Restore session after browser refresh.

  useEffect(() => {

    let active = true;

    async function restoreSession() {

      try {

        const result = await refreshApi();

        const profile = await getProfileApi(
          result.access_token
        );

        if (active) {

          setAccessToken(result.access_token);

          setUser(profile);
        }

      } catch {

        if (active) {

          setAccessToken(null);

          setUser(null);
        }

      } finally {

        if (active) {
          setIsInitializing(false);
        }
      }
    }

    void restoreSession();

    return () => {
      active = false;
    };

  }, []);


  async function login(
    credentials: LoginRequest
  ): Promise<void> {

    const result = await loginApi(credentials);

    setAccessToken(result.access_token);

    setUser(result.user);
  }


  async function logout(): Promise<void> {

    // Clear local authentication only after
    // the server confirms successful logout.

    await logoutApi();

    setAccessToken(null);

    setUser(null);
  }


  function hasPermission(
    permission: string
  ): boolean {

    return user?.permissions.includes(
      permission
    ) ?? false;
  }


  function hasRole(role: string): boolean {

    return user?.roles.includes(role) ?? false;
  }


  return (

    <AuthContext.Provider
      value={{
        user,
        accessToken,
        isAuthenticated:
          Boolean(user && accessToken),
        isInitializing,
        login,
        logout,
        hasPermission,
        hasRole,
      }}
    >

      {children}

    </AuthContext.Provider>
  );
}