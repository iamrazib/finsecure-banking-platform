import {
  Navigate,
  Outlet,
} from "react-router-dom";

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

      <div className="loading-screen">

        <h1>403</h1>

        <h2>Access denied</h2>

        <p>
          You do not have permission to
          access this resource.
        </p>

      </div>
    );
  }


  return <Outlet />;
}