import { useState } from "react";

import type { FormEvent } from "react";

import axios from "axios";

import {
  Navigate,
  useNavigate,
} from "react-router-dom";

import {
  Landmark,
  ShieldCheck,
  UserRound,
  LockKeyhole,
  Eye,
  EyeOff,
  ArrowRight,
  LoaderCircle,
  CircleAlert,
  CheckCircle2,
} from "lucide-react";

import { useAuth } from "../hooks/useAuth";

import LoadingScreen from
  "../components/LoadingScreen";

import "../styles/login.css";


export default function Login() {

  const navigate = useNavigate();

  const {
    login,
    isAuthenticated,
    isInitializing,
  } = useAuth();


  const [username, setUsername] = useState("");

  const [password, setPassword] = useState("");

  const [showPassword, setShowPassword] =
    useState(false);

  const [loading, setLoading] =
    useState(false);

  const [error, setError] = useState("");


  async function handleSubmit(
    event: FormEvent<HTMLFormElement>
  ) {

    event.preventDefault();

    if (loading) return;

    setError("");


    if (username.trim().length < 3) {

      setError(
        "Please enter a valid username."
      );

      return;
    }


    if (!password) {

      setError(
        "Please enter your password."
      );

      return;
    }


    setLoading(true);


    try {

      await login({
        username: username.trim(),
        password,
      });

      setPassword("");

      navigate("/dashboard", {
        replace: true,
      });

    } catch (err: unknown) {

      if (axios.isAxiosError(err)) {

        const status = err.response?.status;


        if (status === 401) {

          setError(
            "Invalid credentials or account unavailable."
          );

        } else if (status === 403) {

          setError(
            "Access denied. Please contact support."
          );

        } else if (status === 422) {

          setError(
            "Please check your username and password."
          );

        } else if (status === 429) {

          setError(
            "Too many requests. Please try again later."
          );

        } else if (!err.response) {

          setError(
            "Unable to connect to the server. " +
            "Please try again."
          );

        } else {

          setError(
            "Authentication service unavailable."
          );
        }

      } else {

        setError(
          "An unexpected error occurred."
        );
      }

      setPassword("");

    } finally {

      setLoading(false);
    }
  }


  if (isInitializing) {
    return <LoadingScreen />;
  }


  if (isAuthenticated) {

    return (
      <Navigate
        to="/dashboard"
        replace
      />
    );
  }


  return (

    <main className="login-page">

      {/* Left branding panel */}

      <section className="login-brand-panel">

        <div className="brand-header">

          <div className="brand-logo">
            <Landmark size={30} />
          </div>

          <span>FinSecure</span>

        </div>


        <div className="brand-content">

          <div className="brand-tag">
            <ShieldCheck size={16} />
            DIGITAL BANKING PLATFORM
          </div>

          <h1>
            Banking made
            <br />
            secure.
          </h1>

          <p className="brand-description">

            Experience a secure and efficient
            corporate digital banking and
            transaction management platform.

          </p>


          <div className="brand-features">

            <div>
              <CheckCircle2 size={20} />
              <span>Secure authentication</span>
            </div>

            <div>
              <CheckCircle2 size={20} />
              <span>Maker-checker authorization</span>
            </div>

            <div>
              <CheckCircle2 size={20} />
              <span>Transaction monitoring</span>
            </div>

          </div>

        </div>


        <div className="brand-footer">

          <ShieldCheck size={18} />

          <span>
            FinSecure — Portfolio Demonstration
          </span>

        </div>

      </section>


      {/* Right login panel */}

      <section className="login-form-panel">

        <div className="login-form-container">

          <div className="mobile-brand">
            <Landmark size={30} />
            <span>FinSecure</span>
          </div>

          <div className="login-heading">

            <span className="login-eyebrow">
              SECURE ACCESS PORTAL
            </span>

            <h2>Welcome back</h2>

            <p>
              Sign in to access your banking
              workspace.
            </p>

          </div>


          {error && (

            <div
              className="login-error"
              role="alert"
            >

              <CircleAlert size={20} />

              <span>{error}</span>

            </div>
          )}


          <form
            onSubmit={handleSubmit}
            className="login-form"
          >

            <div className="form-group">

              <label htmlFor="username">
                Username
              </label>

              <div className="input-wrapper">

                <UserRound
                  size={20}
                  className="input-icon"
                />

                <input
                  id="username"
                  type="text"
                  value={username}
                  placeholder="Enter your username"
                  onChange={(event) => {
                    setUsername(event.target.value);
                    setError("");
                  }}
                  autoComplete="username"
                  maxLength={100}
                  required
                  disabled={loading}
                />

              </div>

            </div>


            <div className="form-group">

              <label htmlFor="password">
                Password
              </label>

              <div className="input-wrapper">

                <LockKeyhole
                  size={20}
                  className="input-icon"
                />

                <input
                  id="password"
                  type={
                    showPassword
                      ? "text"
                      : "password"
                  }
                  value={password}
                  placeholder="Enter your password"
                  onChange={(event) => {
                    setPassword(event.target.value);
                    setError("");
                  }}
                  autoComplete="current-password"
                  maxLength={128}
                  required
                  disabled={loading}
                />

                <button
                  type="button"
                  className="password-toggle"
                  onClick={() => {
                    setShowPassword(!showPassword);
                  }}
                  aria-label={
                    showPassword
                      ? "Hide password"
                      : "Show password"
                  }
                  aria-pressed={showPassword}
                  disabled={loading}
                >

                  {showPassword
                    ? <EyeOff size={20} />
                    : <Eye size={20} />
                  }

                </button>

              </div>

            </div>


            <button
              type="submit"
              className="login-button"
              disabled={loading}
            >

              {loading ? (

                <>
                  <LoaderCircle
                    size={20}
                    className="spinner"
                  />
                  Signing in...
                </>

              ) : (

                <>
                  Sign in
                  <ArrowRight size={20} />
                </>

              )}

            </button>

          </form>


          <div className="security-notice">

            <ShieldCheck size={18} />

            <span>
              Authorized users only
            </span>

          </div>


          <div className="login-footer">

            © {new Date().getFullYear()} FinSecure.
            All rights reserved.

          </div>

        </div>

      </section>

    </main>
  );
}