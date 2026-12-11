import { useEffect, useState } from "react";
import axiosClient from "./api/axiosClient";
import "./App.css";

interface HealthResponse {
  status: string;
  database: string;
  service: string;
}

function App() {
  const [apiStatus, setApiStatus] =
    useState("Checking...");

  const [dbStatus, setDbStatus] =
    useState("Checking...");

  useEffect(() => {
    axiosClient
      .get("/health/live")
      .then(() => setApiStatus("Connected"))
      .catch(() => setApiStatus("Unavailable"));

    axiosClient
      .get<HealthResponse>("/health/ready")
      .then((response) => {
        setDbStatus(
          response.data.database === "connected"
            ? "Connected"
            : "Unavailable"
        );
      })
      .catch(() => setDbStatus("Unavailable"));
  }, []);

  return (
    <div className="app-container">
      <div className="status-card">
        <h1>FinSecure</h1>

        <h3>Digital Banking Platform</h3>

        <hr />

        <p className="success">
          React TypeScript: Running
        </p>

        <p
          className={
            apiStatus === "Connected"
              ? "success"
              : "error"
          }
        >
          FastAPI: {apiStatus}
        </p>

        <p
          className={
            dbStatus === "Connected"
              ? "success"
              : "error"
          }
        >
          SQL Server: {dbStatus}
        </p>

        <hr />

        <p>System Integration Dashboard</p>
      </div>
    </div>
  );
}

export default App;