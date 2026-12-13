import { createContext } from "react";

import type {
  AuthUser,
  LoginRequest,
} from "../types/auth";


export interface AuthContextValue {

  user: AuthUser | null;

  accessToken: string | null;

  isAuthenticated: boolean;

  isInitializing: boolean;

  login: (
    credentials: LoginRequest
  ) => Promise<void>;

  logout: () => Promise<void>;

  refreshSession: () => Promise<void>;

  hasPermission: (
    permission: string
  ) => boolean;

  hasRole: (
    role: string
  ) => boolean;
}


export const AuthContext =
  createContext<AuthContextValue | undefined>(
    undefined
  );