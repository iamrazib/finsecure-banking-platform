import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

import AuthProvider from "./context/AuthProvider";

import ProtectedRoute from "./routes/ProtectedRoute";

import DashboardLayout from "./layouts/DashboardLayout";

import Login from "./pages/Login";

import Dashboard from "./pages/Dashboard";

import Profile from "./pages/Profile";

import ModulePlaceholder from "./pages/ModulePlaceholder";

import Accounts from "./pages/Accounts";

import AccountDetails from "./pages/AccountDetails";


export default function App() {

  return (

    <BrowserRouter>

      <AuthProvider>

        <Routes>

          {/* Public authentication route */}

          <Route
            path="/login"
            element={<Login />}
          />


          {/* Authenticated banking workspace */}

          <Route element={<ProtectedRoute />}>

            <Route element={<DashboardLayout />}>

              {/* Dashboard */}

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


              {/* Account management */}

              <Route
                element={
                  <ProtectedRoute
                    permission="ACCOUNT_VIEW"
                  />
                }
              >

                <Route
                  path="/accounts"
                  element={<Accounts />}
                />

                <Route
                  path="/accounts/:accountId"
                  element={<AccountDetails />}
                />

              </Route>


              {/* Maker operations */}

              <Route
                element={
                  <ProtectedRoute
                    permission="TRANSACTION_CREATE"
                  />
                }
              >

                <Route
                  path="/beneficiaries"
                  element={
                    <ModulePlaceholder
                      title="Beneficiaries"
                      description="Manage registered payment beneficiaries."
                    />
                  }
                />

                <Route
                  path="/fund-transfer"
                  element={
                    <ModulePlaceholder
                      title="Fund Transfer"
                      description="Initiate secure banking transactions."
                    />
                  }
                />

              </Route>


              {/* Checker operations */}

              <Route
                element={
                  <ProtectedRoute
                    permission="TRANSACTION_APPROVE"
                  />
                }
              >

                <Route
                  path="/approvals"
                  element={
                    <ModulePlaceholder
                      title="Pending Approvals"
                      description="Review and authorize pending banking transactions."
                    />
                  }
                />

              </Route>


              {/* Transaction monitoring */}

              <Route
                element={
                  <ProtectedRoute
                    permission="TRANSACTION_VIEW"
                  />
                }
              >

                <Route
                  path="/transactions"
                  element={
                    <ModulePlaceholder
                      title="Transaction History"
                      description="Search and monitor banking transactions."
                    />
                  }
                />

              </Route>


              {/* Reports */}

              <Route
                element={
                  <ProtectedRoute
                    permission="REPORT_VIEW"
                  />
                }
              >

                <Route
                  path="/reports"
                  element={
                    <ModulePlaceholder
                      title="Reports"
                      description="View financial and operational reports."
                    />
                  }
                />

              </Route>


              {/* Audit */}

              <Route
                element={
                  <ProtectedRoute
                    permission="AUDIT_VIEW"
                  />
                }
              >

                <Route
                  path="/audit-logs"
                  element={
                    <ModulePlaceholder
                      title="Audit Logs"
                      description="Monitor user activities and security events."
                    />
                  }
                />

              </Route>


              {/* Administration */}

              <Route
                element={
                  <ProtectedRoute
                    permission="USER_VIEW"
                  />
                }
              >

                <Route
                  path="/users"
                  element={
                    <ModulePlaceholder
                      title="User Management"
                      description="Manage users and assigned roles."
                    />
                  }
                />

              </Route>


              {/* User profile */}

              <Route
                path="/profile"
                element={<Profile />}
              />

            </Route>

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


          {/* Unknown routes */}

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