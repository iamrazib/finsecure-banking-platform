import { NavLink } from "react-router-dom";

import {
  Landmark,
  PanelLeftClose,
  PanelLeftOpen,
} from "lucide-react";

import { useAuth } from "../hooks/useAuth";
import { navigationItems } from "../config/navigation";

interface SidebarProps {
  collapsed: boolean;
  mobileOpen: boolean;
  onToggle: () => void;
  onNavigate: () => void;
}

export default function Sidebar({
  collapsed,
  mobileOpen,
  onToggle,
  onNavigate,
}: SidebarProps) {

  const { user, hasPermission } = useAuth();

  const permittedItems = navigationItems.filter(
    (item) =>
      !item.permission ||
      hasPermission(item.permission)
  );

  return (
    <aside
      id="banking-sidebar"
      className={[
        "bank-sidebar",
        collapsed ? "is-collapsed" : "",
        mobileOpen ? "is-mobile-open" : "",
      ].join(" ")}
    >
      <div className="sidebar-brand">

        <Landmark size={30} />

        <span className="sidebar-text">
          FinSecure
        </span>

      </div>

      <button
        type="button"
        className="sidebar-collapse"
        onClick={onToggle}
        aria-label={
          collapsed
            ? "Expand sidebar"
            : "Collapse sidebar"
        }
      >
        {collapsed
          ? <PanelLeftOpen size={19} />
          : <PanelLeftClose size={19} />}
      </button>

      <div className="sidebar-section-label">
        BANKING WORKSPACE
      </div>

      <nav
        className="sidebar-navigation"
        aria-label="Banking navigation"
      >
        {permittedItems.map((item) => {

          const Icon = item.icon;

          return (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.path === "/dashboard"}
              title={item.title}
              aria-label={item.title}
              onClick={onNavigate}
              className={({ isActive }) =>
                `sidebar-link ${
                  isActive ? "active" : ""
                }`
              }
            >
              <Icon size={20} />

              <span className="sidebar-text">
                {item.title}
              </span>

            </NavLink>
          );
        })}
      </nav>

      <div className="sidebar-footer">

        <div className="user-avatar">
          {user?.username.charAt(0).toUpperCase()}
        </div>

        <div className="sidebar-user-details">

          <strong>{user?.username}</strong>

          <small>
            {user?.roles.join(", ")}
          </small>

        </div>

      </div>
    </aside>
  );
}