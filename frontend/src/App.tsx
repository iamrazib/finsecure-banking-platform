import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

import AuthProvider from
  "./context/AuthProvider";

import ProtectedRoute from
  "./routes/ProtectedRoute";

import Login from "./pages/Login";

import Dashboard from "./pages/Dashboard";


export default function App() {

  return (

    <BrowserRouter>

      <AuthProvider>

        <Routes>

          {/* Public login page */}

          <Route
            path="/login"
            element={<Login />}
          />


          {/* Protected banking routes */}

          <Route

            element={
              <ProtectedRoute
                permission="DASHBOARD_VIEW"
              />
            }

          >

            <Route
              path="/dashboard"
              element={<Dashboard />}
            />

          </Route>


          {/* Default route */}

          <Route
            path="/"
            element={
              <Navigate
                to="/dashboard"
                replace
              />
            }
          />


          {/* Unknown route */}

          <Route
            path="*"
            element={
              <Navigate
                to="/"
                replace
              />
            }
          />

        </Routes>

      </AuthProvider>

    </BrowserRouter>
  );
}