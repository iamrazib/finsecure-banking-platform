import axios from "axios";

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


export interface SessionState {

  user: AuthUser | null;

  accessToken: string | null;

  expiresAt: number;
}


let session: SessionState = {

  user: null,

  accessToken: null,

  expiresAt: 0,
};


const listeners = new Set<() => void>();


let renewalPromise: Promise<SessionState> | null =
  null;


let sessionGeneration = 0;

let authenticationBusy = false;


export function getSession(): SessionState {

  return session;
}


export function subscribeSession(
  listener: () => void
): () => void {

  listeners.add(listener);

  return () => {
    listeners.delete(listener);
  };
}


function publishSession(
  nextSession: SessionState
): void {

  session = nextSession;

  listeners.forEach((listener) => {
    listener();
  });
}


export function clearSession(): void {

  sessionGeneration += 1;

  publishSession({

    user: null,

    accessToken: null,

    expiresAt: 0,

  });
}


export function isAuthenticationBusy(): boolean {

  return authenticationBusy;
}


export function renewSession(): Promise<SessionState> {

  if (authenticationBusy) {

    return Promise.reject(
      new Error("Authentication operation in progress")
    );
  }


  if (renewalPromise) {

    return renewalPromise;
  }


  const generation = sessionGeneration;


  renewalPromise = (async () => {

    try {

      const result = await refreshApi();

      const profile = await getProfileApi(
        result.access_token
      );


      if (generation !== sessionGeneration) {

        throw new Error("Session has changed");
      }


      const nextSession: SessionState = {

        user: profile,

        accessToken: result.access_token,

        expiresAt:

          Date.now() +
          result.expires_in * 1000,

      };


      publishSession(nextSession);

      return nextSession;


    } catch (error: unknown) {

      if (
        generation === sessionGeneration &&
        axios.isAxiosError(error) &&
        error.response?.status === 401
      ) {

        clearSession();
      }

      throw error;


    } finally {

      renewalPromise = null;
    }

  })();


  return renewalPromise;
}


export async function startSession(
  credentials: LoginRequest
): Promise<void> {

  if (authenticationBusy) {

    throw new Error(
      "Authentication operation in progress"
    );
  }

  authenticationBusy = true;


  try {

    if (renewalPromise) {

      await renewalPromise.catch(() => undefined);
    }


    const result = await loginApi(credentials);

    sessionGeneration += 1;


    publishSession({

      user: result.user,

      accessToken: result.access_token,

      expiresAt:
        Date.now() + result.expires_in * 1000,

    });


  } finally {

    authenticationBusy = false;
  }
}


export async function endSession(): Promise<void> {

  if (authenticationBusy) {

    throw new Error(
      "Authentication operation in progress"
    );
  }

  authenticationBusy = true;


  try {

    if (renewalPromise) {

      await renewalPromise.catch(() => undefined);
    }


    await logoutApi();

    clearSession();


  } finally {

    authenticationBusy = false;
  }
}