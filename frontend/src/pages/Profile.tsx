import { useState } from "react";

import {
  RefreshCw,
  LoaderCircle,
} from "lucide-react";

import {
  getApiErrorMessage,
} from "../api/apiError";

import {
  UserRound,
  KeyRound,
  CheckCircle2,
} from "lucide-react";

import { useAuth } from "../hooks/useAuth";

import "../styles/dashboard.css";

export default function Profile() {

  const {
    user,
    refreshSession,
  } = useAuth();


  const [refreshing, setRefreshing] =
    useState(false);


  const [message, setMessage] =
    useState("");


  const [error, setError] =
    useState("");


  async function handleRefreshPermissions() {

    if (refreshing) return;


    setRefreshing(true);

    setMessage("");

    setError("");


    try {

      await refreshSession();

      setMessage(
        "Your profile and permissions have been updated."
      );


    } catch (err: unknown) {

      setError(
        getApiErrorMessage(err)
      );


    } finally {

      setRefreshing(false);
    }
  }

  return (
    <section>

      <div className="workspace-heading">

        <h1>My Profile</h1>

        <p>
          View your account information,
          assigned roles and permissions.
        </p>

      </div>

      <div className="profile-toolbar">

        <button

          type="button"

          className="profile-refresh-button"

          disabled={refreshing}

          onClick={handleRefreshPermissions}

        >

          {refreshing

            ? <LoaderCircle
                size={18}
                className="spinner"
              />

            : <RefreshCw size={18} />

          }

          {refreshing

            ? "Refreshing..."

            : "Refresh Permissions"

          }

        </button>

      </div>


      {message && (

        <div

          className="profile-success"

          role="status"

        >

          {message}

        </div>

      )}


      {error && (

        <div

          className="dashboard-error"

          role="alert"

        >

          {error}

        </div>

      )}

      <div className="dashboard-grid">

        <section className="info-card">

          <div className="info-heading">
            <UserRound size={22} />
            <h2>User Profile</h2>
          </div>

          {[
            ["User ID", user?.id],
            ["Username", user?.username],
            ["Full name", user?.full_name],
            ["Email", user?.email],
          ].map(([label, value]) => (
            <div
              className="profile-row"
              key={label}
            >
              <span>{label}</span>
              <strong>{value}</strong>
            </div>
          ))}

          <div className="profile-row">

            <span>Assigned roles</span>

            <div className="role-list">

              {user?.roles.map((role) => (
                <span
                  className="role-tag"
                  key={role}
                >
                  {role}
                </span>
              ))}

            </div>

          </div>

        </section>

        <section className="info-card">

          <div className="info-heading">
            <KeyRound size={22} />
            <h2>Assigned Permissions</h2>
          </div>

          <div className="permission-list">

            {user?.permissions.map(
              (permission) => (
                <div key={permission}>

                  <CheckCircle2 size={17} />

                  <span>{permission}</span>

                </div>
              )
            )}

          </div>

        </section>

      </div>

    </section>
  );
}