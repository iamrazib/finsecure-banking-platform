import {
  Navigate,
  Outlet,
  Link,
} from "react-router-dom";

import { ShieldAlert } from "lucide-react";

import { useAuth } from "../hooks/useAuth";

import LoadingScreen from
  "../components/LoadingScreen";


interface ProtectedRouteProps {

  permission?: string;
}


export default function ProtectedRoute({
  permission,
}: ProtectedRouteProps) {

  const {

    isAuthenticated,

    isInitializing,

    hasPermission,

  } = useAuth();


  if (isInitializing) {

    return <LoadingScreen />;
  }


  if (!isAuthenticated) {

    return (

      <Navigate

        to="/login"

        replace

      />

    );
  }


  if (
    permission &&
    !hasPermission(permission)
  ) {

    return (

      <section className="access-denied">

        <div className="access-denied-icon">

          <ShieldAlert size={42} />

        </div>

        <span className="access-denied-code">
          ERROR 403
        </span>

        <h1>Access denied</h1>

        <p>

          You do not have the required permission
          to access this banking resource.

        </p>

        <Link

          to={

            hasPermission("DASHBOARD_VIEW")

              ? "/dashboard"

              : "/profile"

          }

          className="access-denied-button"

        >

          Return to workspace

        </Link>

      </section>
    );
  }


  return <Outlet />;
}