import { useEffect, useState } from "react";

import type { FormEvent } from "react";

import { Link } from "react-router-dom";

import {
  UsersRound,
  CircleCheck,
  Clock,
  CircleX,
  Ban,
  Plus,
  Search,
  RefreshCw,
  Eye,
  ChevronLeft,
  ChevronRight,
  LoaderCircle,
  CircleAlert,
  Inbox,
  ShieldCheck,
} from "lucide-react";

import { useAuth } from "../hooks/useAuth";

import {
  getBeneficiaries,
  getBeneficiarySummary,
} from "../api/beneficiaryApi";

import {
  getApiErrorMessage,
} from "../api/apiError";

import {
  formatLabel,
} from "../utils/formatters";

import type {
  BeneficiaryStatus,
  BeneficiaryFilters,
  BeneficiaryListResponse,
  BeneficiarySummary,
} from "../types/beneficiary";

import "../styles/accounts.css";
import "../styles/beneficiaries.css";


export default function Beneficiaries() {

  const { hasPermission } = useAuth();

  const [summary, setSummary] =
    useState<BeneficiarySummary | null>(null);

  const [data, setData] =
    useState<BeneficiaryListResponse | null>(null);

  const [search, setSearch] = useState("");

  const [status, setStatus] =
    useState<BeneficiaryStatus | "">("");

  const [filters, setFilters] =
    useState<BeneficiaryFilters>({
      page: 1,
      page_size: 10,
    });

  const [loading, setLoading] = useState(true);

  const [error, setError] = useState("");

  const [summaryError, setSummaryError] =
    useState("");

  const [refreshCount, setRefreshCount] =
    useState(0);


  useEffect(() => {

    const controller = new AbortController();

    getBeneficiarySummary(controller.signal)

      .then((result) => {
        if (!controller.signal.aborted) {
          setSummary(result);
          setSummaryError("");
        }
      })

      .catch((err: unknown) => {
        if (!controller.signal.aborted) {
          setSummary(null);
          setSummaryError(getApiErrorMessage(err));
        }
      });

    return () => controller.abort();

  }, [refreshCount]);


  useEffect(() => {

    const controller = new AbortController();

    getBeneficiaries(
      filters,
      controller.signal
    )

      .then((result) => {
        if (!controller.signal.aborted) {
          setData(result);
          setError("");
        }
      })

      .catch((err: unknown) => {
        if (!controller.signal.aborted) {
          setData(null);
          setError(getApiErrorMessage(err));
        }
      })

      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      });

    return () => controller.abort();

  }, [filters, refreshCount]);


  function applyFilters(
    event: FormEvent<HTMLFormElement>
  ) {

    event.preventDefault();

    setLoading(true);
    setError("");
    setData(null);

    setFilters((previous) => ({
      search: search.trim() || undefined,
      status: status || undefined,
      page: 1,
      page_size: previous.page_size,
    }));
  }


  function resetFilters() {

    setSearch("");
    setStatus("");
    setLoading(true);
    setError("");
    setData(null);

    setFilters({
      page: 1,
      page_size: 10,
    });
  }


  function changePage(page: number) {

    setLoading(true);
    setData(null);
    setError("");

    setFilters((previous) => ({
      ...previous,
      page,
    }));
  }


  function changePageSize(pageSize: number) {

    setLoading(true);
    setData(null);
    setError("");

    setFilters((previous) => ({
      ...previous,
      page: 1,
      page_size: pageSize,
    }));
  }


  function refresh() {

    setLoading(true);
    setData(null);
    setSummary(null);
    setError("");
    setSummaryError("");

    setRefreshCount((previous) => previous + 1);
  }


  const cards = [

    {
      label: "Total Beneficiaries",
      value: summary?.total_beneficiaries,
      icon: UsersRound,
    },

    {
      label: "Active",
      value: summary?.active_beneficiaries,
      icon: CircleCheck,
    },

    {
      label: "Pending Approval",
      value: summary?.pending_beneficiaries,
      icon: Clock,
    },

    {
      label: "Rejected",
      value: summary?.rejected_beneficiaries,
      icon: CircleX,
    },

    {
      label: "Inactive",
      value: summary?.inactive_beneficiaries,
      icon: Ban,
    },

  ];


  return (

    <section className="beneficiary-page">

      <div className="accounts-page-heading">

        <div className="workspace-heading">

          <h1>Beneficiaries</h1>

          <p>
            Manage registered payment beneficiaries.
          </p>

        </div>

        <div className="beneficiary-toolbar">

          {hasPermission("BENEFICIARY_APPROVE") && (

            <Link
              to="/beneficiaries/pending"
              className="account-button secondary"
            >
              <ShieldCheck size={18} />
              Pending Approvals
            </Link>

          )}

          {hasPermission("BENEFICIARY_CREATE") && (

            <Link
              to="/beneficiaries/new"
              className="account-button primary"
            >
              <Plus size={18} />
              Add Beneficiary
            </Link>

          )}

          <button
            type="button"
            className="account-button secondary"
            onClick={refresh}
            disabled={loading}
          >

            <RefreshCw size={17} />

            Refresh

          </button>

        </div>

      </div>


      {summaryError && (

        <div className="account-error" role="alert">

          <CircleAlert size={18} />

          {summaryError}

        </div>

      )}


      <div className="beneficiary-summary-grid">

        {cards.map((card) => {

          const Icon = card.icon;

          return (

            <article
              className="account-summary-card"
              key={card.label}
            >

              <div className="summary-card-top">

                <span>{card.label}</span>

                <Icon size={22} />

              </div>

              <h2>{card.value ?? "—"}</h2>

            </article>

          );
        })}

      </div>


      <article className="account-panel">

        <div className="account-panel-heading">

          <UsersRound size={22} />

          <h2>Registered Beneficiaries</h2>

        </div>


        <form
          className="account-filter-form"
          onSubmit={applyFilters}
        >

          <div className="account-search">

            <Search size={18} />

            <input
              type="search"
              aria-label="Search beneficiaries"
              placeholder="Search name, nickname or account..."
              maxLength={100}
              value={search}
              onChange={(event) =>
                setSearch(event.target.value)
              }
            />

          </div>


          <select
            aria-label="Beneficiary status"
            value={status}
            onChange={(event) =>
              setStatus(
                event.target.value as
                  BeneficiaryStatus | ""
              )
            }
          >

            <option value="">All statuses</option>
            <option value="ACTIVE">Active</option>
            <option value="PENDING">Pending</option>
            <option value="REJECTED">Rejected</option>
            <option value="INACTIVE">Inactive</option>

          </select>


          <button
            type="submit"
            className="account-button primary"
          >
            <Search size={16} />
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


        {loading ? (

          <div className="account-empty-state" role="status">

            <LoaderCircle
              size={35}
              className="spinner"
            />

            <p>Loading beneficiaries...</p>

          </div>

        ) : error ? (

          <div className="account-empty-state" role="alert">

            <CircleAlert size={38} />

            <h3>Unable to load beneficiaries</h3>

            <p>{error}</p>

            <button
              className="account-button secondary"
              onClick={refresh}
            >
              Try again
            </button>

          </div>

        ) : !data?.items.length ? (

          <div className="account-empty-state">

            <Inbox size={40} />

            <h3>No beneficiaries found</h3>

            <p>No records match the selected filters.</p>

          </div>

        ) : (

          <div className="account-table-wrapper">

            <table className="account-table beneficiary-table">

              <thead>

                <tr>
                  <th>Beneficiary</th>
                  <th>Source Account</th>
                  <th>Destination Account</th>
                  <th>Status</th>
                  <th>Created By</th>
                  <th>Action</th>
                </tr>

              </thead>

              <tbody>

                {data.items.map((item) => (

                  <tr key={item.id}>

                    <td>

                      <Link
                        className="account-number"
                        to={`/beneficiaries/${item.id}`}
                      >

                        {item.nickname ||
                          item.beneficiary_name}

                      </Link>

                      <small className="account-title">

                        {item.beneficiary_name}

                      </small>

                    </td>

                    <td>{item.source_account_number}</td>

                    <td>{item.destination_account_number}</td>

                    <td>

                      <span
                        className={
                          `beneficiary-status ${
                            item.status.toLowerCase()
                          }`
                        }
                      >

                        {formatLabel(item.status)}

                      </span>

                    </td>

                    <td>{item.created_by}</td>

                    <td>

                      <Link
                        to={`/beneficiaries/${item.id}`}
                        className="account-view-button"
                      >
                        <Eye size={16} />
                        View
                      </Link>

                    </td>

                  </tr>

                ))}

              </tbody>

            </table>

          </div>

        )}


        {!loading && !error && data && (

          <div className="account-pagination">

            <span>
              {data.total_records} matching beneficiaries
            </span>

            <div className="pagination-controls">

              <select
                aria-label="Records per page"
                value={filters.page_size}
                onChange={(event) =>
                  changePageSize(Number(event.target.value))
                }
              >

                <option value={2}>2 per page</option>
                <option value={5}>5 per page</option>
                <option value={10}>10 per page</option>
                <option value={25}>25 per page</option>

              </select>

              <button
                type="button"
                aria-label="Previous page"
                disabled={data.page <= 1}
                onClick={() => changePage(data.page - 1)}
              >

                <ChevronLeft size={18} />

              </button>

              <span>

                {data.total_pages === 0 ? 0 : data.page}
                {" / "}
                {data.total_pages}

              </span>

              <button
                type="button"
                aria-label="Next page"
                disabled={data.page >= data.total_pages}
                onClick={() => changePage(data.page + 1)}
              >

                <ChevronRight size={18} />

              </button>

            </div>

          </div>

        )}

      </article>

    </section>

  );
}