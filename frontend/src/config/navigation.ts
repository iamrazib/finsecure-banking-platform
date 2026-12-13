import {
  LayoutDashboard,
  Wallet,
  UsersRound,
  ArrowLeftRight,
  ClipboardCheck,
  History,
  ChartNoAxesCombined,
  ShieldCheck,
  UserCog,
  CircleUserRound,
} from "lucide-react";

import type { LucideIcon } from "lucide-react";

export interface NavigationItem {
  title: string;
  path: string;
  icon: LucideIcon;
  permission?: string;
}

export const navigationItems: NavigationItem[] = [
  {
    title: "Dashboard",
    path: "/dashboard",
    icon: LayoutDashboard,
    permission: "DASHBOARD_VIEW",
  },
  {
    title: "Accounts",
    path: "/accounts",
    icon: Wallet,
    permission: "ACCOUNT_VIEW",
  },
  {
    title: "Beneficiaries",
    path: "/beneficiaries",
    icon: UsersRound,
    permission: "TRANSACTION_CREATE",
  },
  {
    title: "Fund Transfer",
    path: "/fund-transfer",
    icon: ArrowLeftRight,
    permission: "TRANSACTION_CREATE",
  },
  {
    title: "Pending Approvals",
    path: "/approvals",
    icon: ClipboardCheck,
    permission: "TRANSACTION_APPROVE",
  },
  {
    title: "Transaction History",
    path: "/transactions",
    icon: History,
    permission: "TRANSACTION_VIEW",
  },
  {
    title: "Reports",
    path: "/reports",
    icon: ChartNoAxesCombined,
    permission: "REPORT_VIEW",
  },
  {
    title: "Audit Logs",
    path: "/audit-logs",
    icon: ShieldCheck,
    permission: "AUDIT_VIEW",
  },
  {
    title: "User Management",
    path: "/users",
    icon: UserCog,
    permission: "USER_VIEW",
  },
  {
    title: "My Profile",
    path: "/profile",
    icon: CircleUserRound,
  },
];