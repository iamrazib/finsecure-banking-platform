import {
  useEffect,
  useState,
} from "react";

import type { FormEvent } from "react";

import { Link } from "react-router-dom";

import {
  Wallet,
  Banknote,
  CircleCheck,
  Search,
  RefreshCw,
  LoaderCircle,
  ChevronLeft,
  ChevronRight,
  Eye,
  CircleAlert,
  ListFilter,
  Inbox,
} from "lucide-react";

import {
  getAccounts,
  getAccountSummary,
} from "../api/accountApi";

import {
  getApiErrorMessage,
} from "../api/apiError";

import {
  formatMoney,
  formatLabel,
} from "../utils/formatters";

import type {
  AccountType,
  AccountStatus,
  AccountFilters,
  AccountSummary,
  AccountListResponse,
} from "../types/account";

import "../styles/accounts.css";


export default function Accounts() {

  const [summary, setSummary] =
    useState<AccountSummary | null>(null);

  const [accountList, setAccountList] =
    useState<AccountListResponse | null>(null);


  // Draft filter values

  const [search, setSearch] = useState("");

  const [accountType, setAccountType] =
    useState<AccountType | "">("");

  const [status, setStatus] =
    useState<AccountStatus | "">("");


  // Applied server-side filters

  const [filters, setFilters] =
    useState<AccountFilters>({
      page: 1,
      page_size: 10,
    });


  const [summaryLoading, setSummaryLoading] =
    useState(true);

  const [listLoading, setListLoading] =
    useState(true);

  const [summaryError, setSummaryError] =
    useState("");

  const [listError, setListError] =
    useState("");

  const [refreshCount, setRefreshCount] =
    useState(0);


  // Load account summary independently.

  useEffect(() => {

    const controller = new AbortController();

    getAccountSummary(controller.signal)

      .then((data) => {

        if (!controller.signal.aborted) {

          setSummary(data);
        }
      })

      .catch((error: unknown) => {

        if (!controller.signal.aborted) {

          setSummaryError(
            getApiErrorMessage(error)
          );
        }
      })

      .finally(() => {

        if (!controller.signal.aborted) {

          setSummaryLoading(false);
        }
      });

    return () => controller.abort();

  }, [refreshCount]);


  // Load account list when filters change.

  useEffect(() => {

    const controller = new AbortController();

    getAccounts(filters, controller.signal)

      .then((data) => {

        if (!controller.signal.aborted) {

          setAccountList(data);
        }
      })

      .catch((error: unknown) => {

        if (!controller.signal.aborted) {

          setListError(
            getApiErrorMessage(error)
          );
        }
      })

      .finally(() => {

        if (!controller.signal.aborted) {

          setListLoading(false);
        }
      });

    return () => controller.abort();

  }, [filters, refreshCount]);


  function applyFilters(
    event: FormEvent<HTMLFormElement>
  ) {

    event.preventDefault();

    setListLoading(true);

    setListError("");

    setAccountList(null);

    setFilters((previous) => ({

      search: search.trim() || undefined,

      account_type: accountType || undefined,

      status: status || undefined,

      page: 1,

      page_size: previous.page_size,

    }));
  }


  function resetFilters() {

    setSearch("");

    setAccountType("");

    setStatus("");

    setListLoading(true);

    setListError("");

    setAccountList(null);

    setFilters({

      page: 1,

      page_size: 10,

    });
  }


  function changePage(page: number) {

    if (page < 1) return;

    setListLoading(true);

    setListError("");

    setAccountList(null);

    setFilters((previous) => ({

      ...previous,

      page,

    }));
  }


  function changePageSize(pageSize: number) {

    setListLoading(true);

    setListError("");

    setAccountList(null);

    setFilters((previous) => ({

      ...previous,

      page: 1,

      page_size: pageSize,

    }));
  }


  function refreshAccounts() {

    setSummaryLoading(true);

    setListLoading(true);

    setSummaryError("");

    setListError("");

    setSummary(null);

    setAccountList(null);

    setRefreshCount(
      (previous) => previous + 1
    );
  }


  const summaryCards = [

    {
      title: "Authorized Accounts",
      value: summary?.total_accounts ?? "—",
      icon: Wallet,
      theme: "blue",
    },

    {
      title: "Total Available Balance",
      value: summary
        ? formatMoney(
            summary.total_available_balance,
            summary.currency
          )
        : "—",
      icon: Banknote,
      theme: "green",
    },

    {
      title: "Active Accounts",
      value: summary?.active_accounts ?? "—",
      icon: CircleCheck,
      theme: "blue",
    },

  ];


  const totalRecords =
    accountList?.total_records ?? 0;

  const totalPages =
    accountList?.total_pages ?? 0;

  const currentPage =
    accountList?.page ?? filters.page;

  const firstRecord =
    accountList?.items.length
      ? (currentPage - 1) *
          filters.page_size + 1
      : 0;

  const lastRecord =
    firstRecord > 0
      ? firstRecord +
          (accountList?.items.length ?? 0) - 1
      : 0;


  return (

    <section className="accounts-page">

      {/* Page heading */}

      <div className="accounts-page-heading">

        <div className="workspace-heading">

          <h1>Accounts</h1>

          <p>
            View and monitor your authorized
            bank accounts.
          </p>

        </div>

        <button
          type="button"
          className="account-button secondary"
          onClick={refreshAccounts}
          disabled={
            summaryLoading || listLoading
          }
        >

          <RefreshCw
            size={17}
            className={
              summaryLoading || listLoading
                ? "spinner"
                : ""
            }
          />

          Refresh

        </button>

      </div>


      {/* Account summary cards */}

      {summaryError && (

        <div
          className="account-error"
          role="alert"
        >

          <CircleAlert size={19} />

          <span>{summaryError}</span>

        </div>
      )}


      <div className="account-summary-grid">

        {summaryCards.map((card) => {

          const Icon = card.icon;

          return (

            <article
              className="account-summary-card"
              key={card.title}
            >

              <div className="summary-card-top">

                <span>{card.title}</span>

                <div
                  className={
                    `stat-icon ${card.theme}`
                  }
                >
                  <Icon size={22} />
                </div>

              </div>

              <h2>

                {summaryLoading
                  ? "Loading..."
                  : card.value}

              </h2>

              <small>
                Across authorized accounts
              </small>

            </article>
          );
        })}

      </div>


      {/* Account listing */}

      <article className="account-panel">

        <div className="account-panel-heading">

          <Wallet size={22} />

          <h2>Account List</h2>

        </div>


        {/* Search and filters */}

        <form
          className="account-filter-form"
          onSubmit={applyFilters}
        >

          <div className="account-search">

            <Search size={18} />

            <input
              type="search"
              aria-label="Search accounts"
              placeholder="Search account number or title..."
              value={search}
              maxLength={100}
              onChange={(event) =>
                setSearch(event.target.value)
              }
            />

          </div>


          <select
            aria-label="Account type"
            value={accountType}
            onChange={(event) =>
              setAccountType(
                event.target.value as
                  AccountType | ""
              )
            }
          >

            <option value="">
              All account types
            </option>

            <option value="CURRENT">
              Current
            </option>

            <option value="SAVINGS">
              Savings
            </option>

          </select>


          <select
            aria-label="Account status"
            value={status}
            onChange={(event) =>
              setStatus(
                event.target.value as
                  AccountStatus | ""
              )
            }
          >

            <option value="">
              All statuses
            </option>

            <option value="ACTIVE">
              Active
            </option>

            <option value="DORMANT">
              Dormant
            </option>

            <option value="BLOCKED">
              Blocked
            </option>

            <option value="CLOSED">
              Closed
            </option>

          </select>


          <button
            type="submit"
            className="account-button primary"
          >

            <ListFilter size={17} />

            Search

          </button>


          <button
            type="button"
            className="account-button secondary"
            onClick={resetFilters}
          >
            Reset
          </button>

        </form>


        {/* Loading, error and result states */}

        {listLoading ? (

          <div
            className="account-empty-state"
            role="status"
          >

            <LoaderCircle
              size={35}
              className="spinner"
            />

            <p>Loading authorized accounts...</p>

          </div>

        ) : listError ? (

          <div
            className="account-empty-state"
            role="alert"
          >

            <CircleAlert size={38} />

            <h3>Unable to load accounts</h3>

            <p>{listError}</p>

            <button
              type="button"
              className="account-button secondary"
              onClick={refreshAccounts}
            >
              Try again
            </button>

          </div>

        ) : !accountList?.items.length ? (

          <div className="account-empty-state">

            <Inbox size={42} />

            <h3>No accounts found</h3>

            <p>
              No authorized accounts match
              the selected filters.
            </p>

            <button
              type="button"
              className="account-button secondary"
              onClick={resetFilters}
            >
              Clear filters
            </button>

          </div>

        ) : (

          <div className="account-table-wrapper">

            <table className="account-table">

              <thead>

                <tr>

                  <th>Account Number / Title</th>

                  <th>Account Type</th>

                  <th className="amount-cell">
                    Ledger Balance
                  </th>

                  <th className="amount-cell">
                    Available Balance
                  </th>

                  <th>Status</th>

                  <th>Action</th>

                </tr>

              </thead>

              <tbody>

                {accountList.items.map(
                  (account) => (

                    <tr key={account.id}>

                      <td>

                        <Link
                          to={
                            `/accounts/${account.id}`
                          }
                          className="account-number"
                        >

                          {account.account_number}

                        </Link>

                        <small
                          className="account-title"
                        >

                          {account.account_title}

                        </small>

                      </td>

                      <td>

                        {formatLabel(
                          account.account_type
                        )}

                      </td>

                      <td className="amount-cell">

                        {formatMoney(
                          account.balance,
                          account.currency
                        )}

                      </td>

                      <td
                        className={
                          "amount-cell " +
                          "available-amount"
                        }
                      >

                        {formatMoney(
                          account.available_balance,
                          account.currency
                        )}

                      </td>

                      <td>

                        <span
                          className={
                            "account-status " +
                            account.status.toLowerCase()
                          }
                        >

                          {formatLabel(
                            account.status
                          )}

                        </span>

                      </td>

                      <td>

                        <Link
                          to={
                            `/accounts/${account.id}`
                          }
                          className="account-view-button"
                        >

                          <Eye size={16} />

                          View

                        </Link>

                      </td>

                    </tr>
                  )
                )}

              </tbody>

            </table>

          </div>

        )}


        {/* Server-side pagination */}

        {!listLoading &&
          !listError &&
          accountList && (

            <div className="account-pagination">

              <span>

                Showing {firstRecord}–{lastRecord}
                {" "}of {totalRecords} accounts

              </span>

              <div className="pagination-controls">

                <select
                  aria-label="Records per page"
                  value={filters.page_size}
                  onChange={(event) =>
                    changePageSize(
                      Number(event.target.value)
                    )
                  }
                >

                  <option value={2}>
                    2 per page
                  </option>

                  <option value={5}>
                    5 per page
                  </option>

                  <option value={10}>
                    10 per page
                  </option>

                  <option value={25}>
                    25 per page
                  </option>

                  <option value={50}>
                    50 per page
                  </option>

                </select>

                <button
                  type="button"
                  aria-label="Previous page"
                  disabled={currentPage <= 1}
                  onClick={() =>
                    changePage(currentPage - 1)
                  }
                >

                  <ChevronLeft size={18} />

                </button>

                <span>

                  {totalPages === 0
                    ? 0
                    : currentPage}
                  {" / "}
                  {totalPages}

                </span>

                <button
                  type="button"
                  aria-label="Next page"
                  disabled={
                    currentPage >= totalPages
                  }
                  onClick={() =>
                    changePage(currentPage + 1)
                  }
                >

                  <ChevronRight size={18} />

                </button>

              </div>

            </div>
          )}

      </article>

      <p className="account-data-notice">

        Balances represent fictional demonstration
        accounts. Available balance alone does not
        determine transfer eligibility.

      </p>

    </section>
  );
}