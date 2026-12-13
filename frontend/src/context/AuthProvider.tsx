import {
  useEffect,
  useState,
  useSyncExternalStore,
} from "react";

import type { ReactNode } from "react";

import { AuthContext } from "./authContext";

import {
  getSession,
  subscribeSession,
  startSession,
  endSession,
  renewSession,
  isAuthenticationBusy,
} from "../security/sessionManager";

import type {
  LoginRequest,
} from "../types/auth";


interface AuthProviderProps {

  children: ReactNode;
}


export default function AuthProvider({
  children,
}: AuthProviderProps) {

  const session = useSyncExternalStore(

    subscribeSession,

    getSession

  );


  const [isInitializing, setIsInitializing] =
    useState(true);


  // Restore session on page reload.

  useEffect(() => {

    let active = true;


    async function restoreSession() {

      try {

        await renewSession();

      } catch {

        // No valid session or service unavailable.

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


  // Renew the access token shortly before expiry.

  useEffect(() => {

    if (!session.accessToken) {

      return;
    }


    const remainingTime =

      session.expiresAt - Date.now();


    const refreshDelay = Math.max(

      1000,

      remainingTime - 30000

    );


    let active = true;

    let timerId: ReturnType<typeof setTimeout>;


    async function refresh() {

      if (!active) return;


      if (isAuthenticationBusy()) {

        timerId = setTimeout(refresh, 5000);

        return;
      }


      try {

        await renewSession();

      } catch {

        // Retry temporary connection failures.
        // A rejected session is cleared by
        // the session manager.

        if (
          active &&
          getSession().accessToken
        ) {

          timerId = setTimeout(
            refresh,
            15000
          );
        }
      }
    }


    timerId = setTimeout(

      refresh,

      refreshDelay

    );


    return () => {

      active = false;

      clearTimeout(timerId);
    };

  }, [
    session.accessToken,
    session.expiresAt,
  ]);


  async function login(
    credentials: LoginRequest
  ): Promise<void> {

    await startSession(credentials);
  }


  async function logout(): Promise<void> {

    await endSession();
  }


  async function refreshSession(): Promise<void> {

    await renewSession();
  }


  function hasPermission(
    permission: string
  ): boolean {

    return session.user?.permissions.includes(
      permission
    ) ?? false;
  }


  function hasRole(
    role: string
  ): boolean {

    return session.user?.roles.includes(
      role
    ) ?? false;
  }


  return (

    <AuthContext.Provider

      value={{

        user: session.user,

        accessToken: session.accessToken,

        isAuthenticated: Boolean(

          session.user &&
          session.accessToken

        ),

        isInitializing,

        login,

        logout,

        refreshSession,

        hasPermission,

        hasRole,

      }}

    >

      {children}

    </AuthContext.Provider>
  );
}