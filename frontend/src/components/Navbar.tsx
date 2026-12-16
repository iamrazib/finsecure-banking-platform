import { useState } from "react";

import {
  Menu,
  LogOut,
  LoaderCircle,
} from "lucide-react";

import {
  useLocation,
  useNavigate,
  Link,
} from "react-router-dom";

import { useAuth } from "../hooks/useAuth";
import { navigationItems } from "../config/navigation";

interface NavbarProps {
  onMenuClick: () => void;
}

export default function Navbar({
  onMenuClick,
}: NavbarProps) {

  const location = useLocation();
  const navigate = useNavigate();

  const { user, logout } = useAuth();
  const [loggingOut, setLoggingOut] = useState(false);
  const [error, setError] = useState("");

  const matchedNavigation =
    navigationItems.find(
      (item) =>
        location.pathname === item.path ||
        location.pathname.startsWith(
          `${item.path}/`
        )
    );

  // Dynamic page breadcrumbs
  const pageTitle =
    location.pathname === "/beneficiaries/new"
      ? "Beneficiaries / Add Beneficiary"

      : location.pathname === "/beneficiaries/pending"
        ? "Beneficiaries / Pending Approvals"

        : location.pathname.startsWith("/beneficiaries/")
          ? "Beneficiaries / Details"

          : location.pathname.startsWith("/accounts/")
            ? "Accounts / Details"

            : matchedNavigation?.title ?? "Workspace";

            
  async function handleLogout() {

    if (loggingOut) return;

    setLoggingOut(true);
    setError("");

    try {
      await logout();
      navigate("/login", { replace: true });
    } catch {
      setError(
        "Logout could not be completed. Please retry."
      );
    } finally {
      setLoggingOut(false);
    }
  }

  return (
    <header className="bank-navbar">
      <div className="navbar-left">
        <button
          type="button"
          className="navbar-menu-button"
          onClick={onMenuClick}
          aria-label="Toggle navigation"
          aria-controls="banking-sidebar"
        >
          <Menu size={23} />
        </button>

        <div className="navbar-breadcrumb">
          <span>Workspace</span>
          <span>/</span>
          <strong>{pageTitle}</strong>
        </div>

      </div>

      <div className="navbar-right">
        <Link
          to="/profile"
          className="navbar-profile"
        >

          <div className="user-avatar">
            {user?.username.charAt(0).toUpperCase()}
          </div>

          <div className="navbar-user-details">
            <strong>{user?.username}</strong>
            <small>{user?.roles.join(", ")}</small>
          </div>

        </Link>

        <button
          type="button"
          className="navbar-logout"
          onClick={handleLogout}
          disabled={loggingOut}
          aria-label="Logout"
        >
          {loggingOut
            ? <LoaderCircle
                size={18}
                className="spinner"
              />
            : <LogOut size={18} />}

          <span>Logout</span>

        </button>

      </div>

      {error && (
        <div className="navbar-error" role="alert">
          {error}
        </div>
      )}

    </header>
  );
}