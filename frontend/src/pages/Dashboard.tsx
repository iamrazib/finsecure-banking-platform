import { useEffect, useState } from "react";

import {
  getCurrentProfile,
} from "../api/profileApi";

import {
  Wallet,
  Clock3,
  CircleCheck,
  CircleX,
  Activity,
  Server,
  Database,
  ShieldCheck,
  RefreshCw,
} from "lucide-react";

import { useAuth } from "../hooks/useAuth";
import axiosClient from "../api/axiosClient";

import "../styles/dashboard.css";

type ServiceStatus =
  | "Checking"
  | "Connected"
  | "Unavailable";

const statistics = [
  {
    title: "Transaction Volume",
    icon: Wallet,
    theme: "blue",
  },
  {
    title: "Pending Approvals",
    icon: Clock3,
    theme: "amber",
  },
  {
    title: "Successful Transactions",
    icon: CircleCheck,
    theme: "green",
  },
  {
    title: "Rejected Transactions",
    icon: CircleX,
    theme: "red",
  },
];

export default function Dashboard() {

  const { user } = useAuth();

  const [apiStatus, setApiStatus] =
    useState<ServiceStatus>("Checking");

  const [dbStatus, setDbStatus] =
    useState<ServiceStatus>("Checking");

  const [authStatus, setAuthStatus] =
    useState<ServiceStatus>("Checking");  

  const [refreshCount, setRefreshCount] =
    useState(0);

  useEffect(() => {

    const controller = new AbortController();

    axiosClient
      .get("/health/live", {
        signal: controller.signal,
      })
      .then((response) => {
        if (!controller.signal.aborted) {
          setApiStatus(
            response.data.status === "healthy"
              ? "Connected"
              : "Unavailable"
          );
        }
      })
      .catch(() => {
        if (!controller.signal.aborted) {
          setApiStatus("Unavailable");
        }
      });

    axiosClient
      .get("/health/ready", {
        signal: controller.signal,
      })
      .then((response) => {
        if (!controller.signal.aborted) {
          setDbStatus(
            response.data.database === "connected"
              ? "Connected"
              : "Unavailable"
          );
        }
      })
      .catch(() => {
        if (!controller.signal.aborted) {
          setDbStatus("Unavailable");
        }
      });

    getCurrentProfile()

  .then(() => {
    if (!controller.signal.aborted) {
      setAuthStatus("Connected");
    }
  })

  .catch(() => {
    if (!controller.signal.aborted) {
      setAuthStatus("Unavailable");
    }
  });  

    return () => controller.abort();

  }, [refreshCount]);

  function refreshStatus() {

    setApiStatus("Checking");
    setDbStatus("Checking");
    setAuthStatus("Checking");

    setRefreshCount(
      (previous) => previous + 1
    );
  }

  const services = [
    {
      name: "FastAPI Backend",
      icon: Server,
      status: apiStatus,
    },
    {
      name: "SQL Server Database",
      icon: Database,
      status: dbStatus,
    },
    {
      name: "Authenticated API Session",
      icon: ShieldCheck,
      status: authStatus,
    },
  ];

  return (
    <section>

      <div className="workspace-heading">

        <h1>Banking Overview</h1>

        <p>
          Welcome, {user?.full_name}.
          Here is your banking workspace.
        </p>

      </div>

      <div className="statistics-grid">

        {statistics.map((item) => {

          const Icon = item.icon;

          return (
            <article
              className="stat-card"
              key={item.title}
            >

              <div className="stat-card-header">

                <span>{item.title}</span>

                <div
                  className={`stat-icon ${item.theme}`}
                >
                  <Icon size={22} />
                </div>

              </div>

              <h2>—</h2>

              <small>
                Transaction module pending
              </small>

            </article>
          );
        })}

      </div>

      <div className="overview-grid">

        <article className="info-card">

          <div className="info-heading">

            <Activity size={22} />

            <h2>Transaction Activity</h2>

          </div>

          <div className="empty-chart">

            <Activity size={44} />

            <h3>No transaction data available</h3>

            <p>
              Transaction analytics will become
              available when the transaction
              module is connected.
            </p>

          </div>

        </article>

        <article className="info-card">

          <div className="status-card-heading">

            <div className="info-heading">
              <ShieldCheck size={22} />
              <h2>System Status</h2>
            </div>

            <button
              type="button"
              className="status-refresh"
              onClick={refreshStatus}
              aria-label="Refresh system status"
            >
              <RefreshCw size={18} />
            </button>

          </div>

          {services.map((service) => {

            const Icon = service.icon;

            return (
              <div
                className="service-row"
                key={service.name}
              >

                <Icon size={20} />

                <span>{service.name}</span>

                <small
                  className={`service-status ${
                    service.status.toLowerCase()
                  }`}
                >
                  {service.status}
                </small>

              </div>
            );
          })}

        </article>

      </div>

      <article className="info-card recent-card">

        <div className="info-heading">

          <Clock3 size={22} />

          <h2>Recent Transactions</h2>

        </div>

        <div className="empty-chart compact">

          <p>
            Transaction history will appear here
            after the banking transaction module
            is implemented.
          </p>

        </div>

      </article>

    </section>
  );
}