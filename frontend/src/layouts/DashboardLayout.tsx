import { useState } from "react";

import { Outlet } from "react-router-dom";

import Sidebar from "../components/Sidebar";
import Navbar from "../components/Navbar";

import "../styles/layout.css";

export default function DashboardLayout() {

  const [collapsed, setCollapsed] =
    useState(false);

  const [mobileOpen, setMobileOpen] =
    useState(false);

  function toggleNavigation() {

    if (window.matchMedia(
      "(max-width: 900px)"
    ).matches) {

      setMobileOpen((previous) => !previous);

    } else {

      setCollapsed((previous) => !previous);
    }
  }

  return (
    <div
      className={`bank-layout ${
        collapsed ? "sidebar-collapsed" : ""
      }`}
    >

      {mobileOpen && (
        <button
          type="button"
          className="mobile-overlay"
          onClick={() => setMobileOpen(false)}
          aria-label="Close navigation"
        />
      )}

      <Sidebar
        collapsed={collapsed}
        mobileOpen={mobileOpen}
        onToggle={toggleNavigation}
        onNavigate={() => setMobileOpen(false)}
      />

      <div className="bank-main">

        <Navbar onMenuClick={toggleNavigation} />

        <main className="bank-content">

          <Outlet />

        </main>

        <footer className="bank-footer">

          <span>
            © {new Date().getFullYear()} FinSecure
          </span>

          <span>
            Portfolio Demonstration Environment
          </span>

        </footer>

      </div>

    </div>
  );
}