import axios from "axios";

import type {
  InternalAxiosRequestConfig,
} from "axios";

import axiosClient from "./axiosClient";

import {
  getSession,
  renewSession,
  clearSession,
  isAuthenticationBusy,
} from "../security/sessionManager";


interface ProtectedRequestConfig
  extends InternalAxiosRequestConfig {

  _retry?: boolean;

  _originalToken?: string;

  _originalUserId?: number;
}


const secureApiClient = axios.create({

  baseURL: axiosClient.defaults.baseURL,

  timeout: 15000,

  withCredentials: true,

  headers: {

    "Content-Type": "application/json",

  },

});


// Request interceptor

secureApiClient.interceptors.request.use(

  async (config: ProtectedRequestConfig) => {

    const baseURL =
      secureApiClient.defaults.baseURL!;

    const destination = new URL(
      config.url ?? "",
      baseURL
    );


    if (
      destination.origin !==
      new URL(baseURL).origin
    ) {

      throw new Error(
        "Untrusted API destination"
      );
    }


    if (isAuthenticationBusy()) {

      throw new Error(
        "Authentication operation in progress"
      );
    }


    let session = getSession();


    if (!session.accessToken || !session.user) {

      throw new Error(
        "Authentication required"
      );
    }


    if (

      session.expiresAt - Date.now() <= 30000

    ) {

      session = await renewSession();
    }


    if (!session.accessToken || !session.user) {

      throw new Error(
        "Authentication required"
      );
    }


    if (
      config._originalUserId !== undefined &&
      config._originalUserId !== session.user.id
    ) {

      throw new Error(
        "Authenticated user has changed"
      );
    }


    config.headers.set(

      "Authorization",

      `Bearer ${session.accessToken}`

    );


    config._originalToken = session.accessToken;

    config._originalUserId = session.user.id;


    return config;
  }

);


// Response interceptor

secureApiClient.interceptors.response.use(

  (response) => response,


  async (error: unknown) => {

    if (!axios.isAxiosError(error)) {

      return Promise.reject(error);
    }


    const originalRequest =

      error.config as
        | ProtectedRequestConfig
        | undefined;


    if (

      error.response?.status !== 401 ||

      !originalRequest

    ) {

      return Promise.reject(error);
    }


    const currentSession = getSession();


    if (

      !currentSession.accessToken ||

      !currentSession.user ||

      isAuthenticationBusy() ||

      currentSession.user.id !==
        originalRequest._originalUserId

    ) {

      return Promise.reject(error);
    }


    if (originalRequest._retry) {

      if (
        currentSession.accessToken ===
        originalRequest._originalToken
      ) {

        clearSession();
      }

      return Promise.reject(error);
    }


    try {

      let updatedSession = currentSession;


      // Another request may have already
      // renewed the original access token.

      if (

        currentSession.accessToken ===
        originalRequest._originalToken

      ) {

        updatedSession = await renewSession();
      }


      if (

        !updatedSession.accessToken ||

        updatedSession.user?.id !==
          originalRequest._originalUserId

      ) {

        return Promise.reject(error);
      }


      const method =

        originalRequest.method?.toUpperCase();


      // Automatically retry read-only requests.

      if (

        method !== "GET" &&

        method !== "HEAD"

      ) {

        return Promise.reject(

          new Error(

            "Session renewed. Request was not " +
            "automatically repeated. Verify its " +
            "status before submitting again."

          )

        );
      }


      originalRequest._retry = true;


      originalRequest.headers.set(

        "Authorization",

        `Bearer ${updatedSession.accessToken}`

      );


      return secureApiClient(originalRequest);


    } catch (refreshError: unknown) {

      return Promise.reject(refreshError);
    }
  }

);


export default secureApiClient;