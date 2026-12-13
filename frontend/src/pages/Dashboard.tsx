import { useState } from "react";

import { useNavigate } from "react-router-dom";

import {
  Landmark,
  LogOut,
  ShieldCheck,
  UserRound,
  CheckCircle2,
  KeyRound,
  LoaderCircle,
} from "lucide-react";

import { useAuth } from "../hooks/useAuth";

import "../styles/dashboard.css";


export default function Dashboard() {

  const navigate = useNavigate();

  const { user, logout } = useAuth();

  const [loggingOut, setLoggingOut] =
    useState(false);

  const [error, setError] = useState("");


  async function handleLogout() {

    if (loggingOut) return;

    setLoggingOut(true);

    setError("");

    try {

      await logout();

      navigate("/login", {
        replace: true,
      });

    } catch {

      setError(
        "Unable to complete secure logout. " +
        "Please try again."
      );

    } finally {

      setLoggingOut(false);
    }
  }


  return (

    <div className="dashboard-page">

      <header className="dashboard-header">

        <div className="dashboard-brand">

          <Landmark size={28} />

          <span>FinSecure</span>

        </div>

        <div className="dashboard-user">

          <UserRound size={20} />

          <span>{user?.username}</span>

          <button
            className="logout-button"
            onClick={handleLogout}
            disabled={loggingOut}
          >

            {loggingOut
              ? <LoaderCircle
                  size={18}
                  className="spinner"
                />
              : <LogOut size={18} />
            }

            {loggingOut
              ? "Signing out..."
              : "Logout"
            }

          </button>

        </div>

      </header>


      <main className="dashboard-content">

        {error && (

          <p
            className="dashboard-error"
            role="alert"
          >
            {error}
          </p>
        )}


        <section className="welcome-card">

          <div>

            <span className="welcome-label">
              FINSECURE DIGITAL BANKING
            </span>

            <h1>
              Welcome, {user?.full_name}
            </h1>

            <p>
              You have successfully signed in
              to your banking workspace.
            </p>

          </div>

          <ShieldCheck size={54} />

        </section>


        <div className="dashboard-grid">

          <section className="info-card">

            <div className="info-heading">

              <UserRound size={22} />

              <h2>User Profile</h2>

            </div>

            <div className="profile-row">
              <span>User ID</span>
              <strong>{user?.id}</strong>
            </div>

            <div className="profile-row">
              <span>Username</span>
              <strong>{user?.username}</strong>
            </div>

            <div className="profile-row">
              <span>Full name</span>
              <strong>{user?.full_name}</strong>
            </div>

            <div className="profile-row">
              <span>Email</span>
              <strong>{user?.email}</strong>
            </div>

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

            <p className="permission-description">

              The following permissions are
              assigned to your current profile.

            </p>

            <div className="permission-list">

              {user?.permissions.map(
                (permission) => (

                  <div key={permission}>

                    <CheckCircle2 size={17} />

                    <span>
                      {permission}
                    </span>

                  </div>

                )
              )}

            </div>

          </section>

        </div>


        <section className="session-notice">

          <ShieldCheck size={24} />

          <div>

            <strong>
              Authenticated Session
            </strong>

            <p>
              Identity and permissions were
              retrieved from the FinSecure API.
            </p>

          </div>

        </section>

      </main>

    </div>
  );
}