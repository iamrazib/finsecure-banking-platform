export type AccountType =
  | "CURRENT"
  | "SAVINGS";

export type AccountStatus =
  | "ACTIVE"
  | "DORMANT"
  | "BLOCKED"
  | "CLOSED";


export interface AccountAccess {

  account_id: number;

  can_view: boolean;

  can_debit: boolean;

  can_approve: boolean;
}


export interface AccountLimit {

  account_id: number;

  per_transaction_limit: string;

  daily_limit: string;

  is_active: boolean;
}


export interface Account {

  id: number;

  account_number: string;

  account_title: string;

  account_type: AccountType;

  currency: string;

  balance: string;

  hold_amount: string;

  available_balance: string;

  branch_code: string;

  branch_name: string;

  status: AccountStatus;

  access: AccountAccess;
}


export interface AccountDetails extends Account {

  customer_number: string;

  customer_name: string;

  customer_type: string;

  created_at: string;

  updated_at: string | null;

  transaction_limit: AccountLimit | null;
}


export interface AccountFilters {

  search?: string;

  account_type?: AccountType;

  status?: AccountStatus;

  page: number;

  page_size: number;
}


export interface AccountListResponse {

  items: Account[];

  total_records: number;

  page: number;

  page_size: number;

  total_pages: number;
}


export interface AccountSummary {

  total_accounts: number;

  active_accounts: number;

  dormant_accounts: number;

  blocked_accounts: number;

  closed_accounts: number;

  total_ledger_balance: string;

  total_hold_amount: string;

  total_available_balance: string;

  currency: string;
}