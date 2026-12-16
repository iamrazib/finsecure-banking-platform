import {
  useEffect,
  useState,
} from "react";

import { Link } from "react-router-dom";

import {
  ArrowLeft,
  ShieldCheck,
  RefreshCw,
  LoaderCircle,
  CircleAlert,
  ClipboardCheck,
  Eye,
  ChevronLeft,
  ChevronRight,
} from "lucide-react";

import {
  getPendingBeneficiaries,
} from "../api/beneficiaryApi";

import {
  getApiErrorMessage,
} from "../api/apiError";

import {
  formatDateTime,
} from "../utils/formatters";

import type {
  BeneficiaryListResponse,
} from "../types/beneficiary";

import "../styles/accounts.css";
import "../styles/beneficiaries.css";


export default function BeneficiaryApprovals() {

  const [data, setData] =
    useState<BeneficiaryListResponse | null>(null);

  const [page, setPage] = useState(1);

  const [loading, setLoading] = useState(true);

  const [error, setError] = useState("");

  const [refreshCount, setRefreshCount] =
    useState(0);


  useEffect(() => {

    const controller = new AbortController();

    getPendingBeneficiaries(
      page,
      10,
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

  }, [page, refreshCount]);


  function refresh() {

    setLoading(true);
    setData(null);
    setError("");

    setRefreshCount((previous) => previous + 1);
  }


  function changePage(nextPage: number) {

    setLoading(true);
    setData(null);
    setError("");
    setPage(nextPage);
  }


  return (

    <section className="beneficiary-page">

      <div className="account-details-toolbar">

        <Link
          to="/beneficiaries"
          className="account-back-link"
        >

          <ArrowLeft size={19} />

          Back to Beneficiaries

        </Link>

        <button
          type="button"
          className="account-button secondary"
          disabled={loading}
          onClick={refresh}
        >

          <RefreshCw size={17} />

          Refresh

        </button>

      </div>


      <div className="workspace-heading">

        <h1>Beneficiary Approvals</h1>

        <p>

          Review beneficiaries submitted for authorization.

        </p>

      </div>


      <article className="account-panel">

        <div className="account-panel-heading">

          <ShieldCheck size={23} />

          <h2>Pending Authorization Queue</h2>

        </div>


        {loading ? (

          <div className="account-empty-state">

            <LoaderCircle
              size={36}
              className="spinner"
            />

            <p>Loading pending beneficiaries...</p>

          </div>

        ) : error ? (

          <div className="account-empty-state" role="alert">

            <CircleAlert size={38} />

            <h3>Unable to load approvals</h3>

            <p>{error}</p>

            <button
              type="button"
              className="account-button secondary"
              onClick={refresh}
            >
              Try again
            </button>

          </div>

        ) : !data?.items.length ? (

          <div className="account-empty-state">

            <ClipboardCheck size={44} />

            <h3>No pending beneficiaries on this page</h3>

            <p>
              No records are available for review here.
            </p>

          </div>

        ) : (

          <div className="account-table-wrapper">

            <table className="account-table beneficiary-table">

              <thead>

                <tr>
                  <th>Beneficiary</th>
                  <th>Source Account</th>
                  <th>Destination Account</th>
                  <th>Registered By</th>
                  <th>Submitted At</th>
                  <th>Action</th>
                </tr>

              </thead>

              <tbody>

                {data.items.map((item) => (

                  <tr key={item.id}>

                    <td>

                      <strong>

                        {item.nickname ||
                          item.beneficiary_name}

                      </strong>

                      <small className="account-title">

                        {item.beneficiary_name}

                      </small>

                    </td>

                    <td>{item.source_account_number}</td>

                    <td>{item.destination_account_number}</td>

                    <td>{item.created_by}</td>

                    <td>

                      {formatDateTime(item.created_at)}

                    </td>

                    <td>

                      <Link
                        to={`/beneficiaries/${item.id}`}
                        className="account-view-button"
                      >

                        <Eye size={16} />

                        Review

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

              {data.total_records} pending beneficiaries

            </span>

            <div className="pagination-controls">

              <button
                type="button"
                aria-label="Previous page"
                disabled={page <= 1}
                onClick={() => changePage(page - 1)}
              >

                <ChevronLeft size={18} />

              </button>

              <span>

                {data.total_pages === 0 ? 0 : page}
                {" / "}
                {data.total_pages}

              </span>

              <button
                type="button"
                aria-label="Next page"
                disabled={page >= data.total_pages}
                onClick={() => changePage(page + 1)}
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