import {
  useEffect,
  useRef,
  useState,
} from "react";

import {
  Link,
  useLocation,
  useParams,
} from "react-router-dom";

import {
  ArrowLeft,
  UsersRound,
  ShieldCheck,
  History,
  CircleCheck,
  CircleX,
  CircleAlert,
  LoaderCircle,
  Ban,
  RefreshCw,
} from "lucide-react";

import {
  getBeneficiaryDetails,
  getBeneficiaryHistory,
  reviewBeneficiary,
} from "../api/beneficiaryApi";

import {
  getApiErrorMessage,
} from "../api/apiError";

import {
  formatLabel,
  formatDateTime,
} from "../utils/formatters";

import type {
  Beneficiary,
  BeneficiaryAction,
  BeneficiaryOperation,
} from "../types/beneficiary";

import "../styles/accounts.css";
import "../styles/beneficiaries.css";


function DetailRow({
  label,
  value,
}: {
  label: string;
  value: string;
}) {

  return (

    <div className="account-detail-row">

      <span>{label}</span>

      <strong>{value}</strong>

    </div>

  );
}


export default function BeneficiaryDetails() {

  const { beneficiaryId } = useParams<{
    beneficiaryId: string;
  }>();

  const id = Number(beneficiaryId);

  // Remount the details content when the ID changes.
  // This prevents displaying a previous beneficiary
  // while loading a different beneficiary.

  if (
    !/^[1-9]\d*$/.test(beneficiaryId ?? "")
    || !Number.isSafeInteger(id)
  ) {

    return (

      <div className="account-empty-state">

        <CircleAlert size={40} />

        <h2>Invalid Beneficiary Reference</h2>

        <Link
          to="/beneficiaries"
          className="account-button secondary"
        >
          Back to Beneficiaries
        </Link>

      </div>

    );
  }

  return (
    <BeneficiaryDetailsContent key={id} id={id} />
  );
}


function BeneficiaryDetailsContent({
  id,
}: {
  id: number;
}) {

  const location = useLocation();

  const submittingRef = useRef(false);

  const [beneficiary, setBeneficiary] =
    useState<Beneficiary | null>(null);

  const [history, setHistory] =
    useState<BeneficiaryAction[]>([]);

  const [loading, setLoading] = useState(true);

  const [submitting, setSubmitting] =
    useState(false);

  const [error, setError] = useState("");

  const [actionError, setActionError] =
    useState("");

  const [historyError, setHistoryError] =
    useState("");

  const [success, setSuccess] = useState(
    location.state?.message ?? ""
  );

  const [remarks, setRemarks] = useState("");

  const [operation, setOperation] =
    useState<BeneficiaryOperation | null>(null);

  const [refreshCount, setRefreshCount] =
    useState(0);


  useEffect(() => {

    const controller = new AbortController();

    getBeneficiaryDetails(id, controller.signal)

      .then((result) => {

        if (!controller.signal.aborted) {

          setBeneficiary(result);

          setError("");
        }
      })

      .catch((err: unknown) => {

        if (!controller.signal.aborted) {

          setBeneficiary(null);

          setError(getApiErrorMessage(err));
        }
      })

      .finally(() => {

        if (!controller.signal.aborted) {

          setLoading(false);
        }
      });


    getBeneficiaryHistory(id, controller.signal)

      .then((result) => {

        if (!controller.signal.aborted) {

          setHistory(result);

          setHistoryError("");
        }
      })

      .catch((err: unknown) => {

        if (!controller.signal.aborted) {

          setHistory([]);

          setHistoryError(getApiErrorMessage(err));
        }
      });

    return () => controller.abort();

  }, [id, refreshCount]);


  function refreshDetails() {

    setLoading(true);
    setBeneficiary(null);
    setHistory([]);
    setError("");
    setHistoryError("");
    setOperation(null);
    setActionError("");

    setRefreshCount((previous) => previous + 1);
  }


  function requestReview(
    nextOperation: BeneficiaryOperation
  ) {

    setActionError("");

    if (
      nextOperation !== "approve"
      && !remarks.trim()
    ) {

      setActionError(
        "Remarks are required for this operation."
      );

      return;
    }

    setOperation(nextOperation);
  }


  async function submitReview() {

    if (
      !operation
      || !beneficiary
      || submittingRef.current
    ) {
      return;
    }

    submittingRef.current = true;

    setSubmitting(true);
    setActionError("");
    setSuccess("");

    try {

      const result = await reviewBeneficiary(

        beneficiary.id,

        operation,

        remarks.trim()

      );

      setBeneficiary(result);

      setSuccess(
        `Beneficiary status updated to ${
          formatLabel(result.status)
        }.`
      );

      setRemarks("");

      setOperation(null);

      // Reload the latest history and current privileges.

      refreshDetails();

    } catch (err: unknown) {

      setActionError(
        getApiErrorMessage(err)
      );

      setOperation(null);

    } finally {

      submittingRef.current = false;

      setSubmitting(false);
    }
  }


  const canReview = beneficiary && (

    beneficiary.can_approve

    || beneficiary.can_reject

    || beneficiary.can_deactivate

  );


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
          disabled={loading || submitting}
          onClick={refreshDetails}
        >

          <RefreshCw size={17} />

          Refresh

        </button>

      </div>


      {success && (

        <div
          className="beneficiary-success"
          role="status"
        >

          <CircleCheck size={19} />

          {success}

        </div>

      )}


      {loading ? (

        <div className="account-panel account-empty-state">

          <LoaderCircle
            size={38}
            className="spinner"
          />

          <p>Loading beneficiary information...</p>

        </div>

      ) : error || !beneficiary ? (

        <div className="account-panel account-empty-state">

          <CircleAlert size={42} />

          <h2>Beneficiary Unavailable</h2>

          <p>{error || "Beneficiary not found."}</p>

        </div>

      ) : (

        <>

          <div className="beneficiary-hero">

            <div className="beneficiary-hero-heading">

              <div>

                <small>INTERNAL BANK BENEFICIARY</small>

                <h1>

                  {beneficiary.nickname ||
                    beneficiary.beneficiary_name}

                </h1>

                <p>{beneficiary.beneficiary_name}</p>

              </div>

              <span
                className={
                  `beneficiary-status ${
                    beneficiary.status.toLowerCase()
                  }`
                }
              >

                {formatLabel(beneficiary.status)}

              </span>

            </div>


            <div className="beneficiary-account-pair">

              <div>

                <small>Source Account</small>

                <strong>
                  {beneficiary.source_account_number}
                </strong>

              </div>

              <div>

                <small>Destination Account</small>

                <strong>
                  {beneficiary.destination_account_number}
                </strong>

              </div>

            </div>

          </div>


          <div className="account-details-grid">

            <article className="account-panel">

              <div className="account-panel-heading">

                <UsersRound size={22} />

                <h2>Registration Information</h2>

              </div>

              <DetailRow
                label="Beneficiary Name"
                value={beneficiary.beneficiary_name}
              />

              <DetailRow
                label="Nickname"
                value={beneficiary.nickname || "—"}
              />

              <DetailRow
                label="Registered By"
                value={beneficiary.created_by}
              />

              <DetailRow
                label="Registration Date"
                value={formatDateTime(
                  beneficiary.created_at
                )}
              />

            </article>


            <article className="account-panel">

              <div className="account-panel-heading">

                <ShieldCheck size={22} />

                <h2>Authorization Information</h2>

              </div>

              <DetailRow
                label="Current Status"
                value={formatLabel(beneficiary.status)}
              />

              <DetailRow
                label="Reviewed By"
                value={beneficiary.reviewed_by || "—"}
              />

              <DetailRow
                label="Reviewed At"
                value={formatDateTime(
                  beneficiary.reviewed_at
                )}
              />

              <DetailRow
                label="Review Remarks"
                value={beneficiary.review_remarks || "—"}
              />

            </article>


            {canReview && (

              <article
                className="account-panel account-full-width"
              >

                <div className="account-panel-heading">

                  <ShieldCheck size={22} />

                  <h2>Checker Authorization</h2>

                </div>


                {actionError && (

                  <div className="account-error" role="alert">

                    <CircleAlert size={18} />

                    {actionError}

                  </div>

                )}


                <div className="beneficiary-field">

                  <label htmlFor="review-remarks">

                    Review Remarks

                  </label>

                  <textarea
                    id="review-remarks"
                    rows={4}
                    maxLength={500}
                    value={remarks}
                    disabled={submitting || !!operation}
                    placeholder="Enter authorization remarks..."
                    onChange={(event) =>
                      setRemarks(event.target.value)
                    }
                  />

                  <small>

                    Remarks are mandatory for rejection
                    and deactivation. {remarks.length}/500

                  </small>

                </div>


                {!operation ? (

                  <div className="beneficiary-form-actions">

                    {beneficiary.can_reject && (

                      <button
                        type="button"
                        className="beneficiary-button danger"
                        onClick={() => requestReview("reject")}
                      >

                        <CircleX size={18} />

                        Reject

                      </button>

                    )}


                    {beneficiary.can_approve && (

                      <button
                        type="button"
                        className="beneficiary-button approve"
                        onClick={() => requestReview("approve")}
                      >

                        <CircleCheck size={18} />

                        Approve

                      </button>

                    )}


                    {beneficiary.can_deactivate && (

                      <button
                        type="button"
                        className="beneficiary-button danger"
                        onClick={() =>
                          requestReview("deactivate")
                        }
                      >

                        <Ban size={18} />

                        Deactivate

                      </button>

                    )}

                  </div>

                ) : (

                  <div className="beneficiary-confirmation">

                    <h3>

                      Confirm {formatLabel(operation)}

                    </h3>

                    <p>

                      Are you sure you want to {operation}
                      {" "}this beneficiary?

                    </p>

                    <DetailRow
                      label="Source Account"
                      value={beneficiary.source_account_number}
                    />

                    <DetailRow
                      label="Destination Account"
                      value={
                        beneficiary.destination_account_number
                      }
                    />

                    <DetailRow
                      label="Remarks"
                      value={remarks.trim() || "—"}
                    />

                    <div className="beneficiary-form-actions">

                      <button
                        type="button"
                        className="account-button secondary"
                        disabled={submitting}
                        onClick={() => setOperation(null)}
                      >
                        Cancel
                      </button>

                      <button
                        type="button"
                        className={
                          `beneficiary-button ${
                            operation === "approve"
                              ? "approve"
                              : "danger"
                          }`
                        }
                        disabled={submitting}
                        onClick={() => void submitReview()}
                      >

                        {submitting && (

                          <LoaderCircle
                            size={17}
                            className="spinner"
                          />

                        )}

                        {submitting
                          ? "Processing..."
                          : `Confirm ${formatLabel(operation)}`}

                      </button>

                    </div>

                  </div>

                )}

              </article>

            )}


            <article
              className="account-panel account-full-width"
            >

              <div className="account-panel-heading">

                <History size={22} />

                <h2>Authorization History</h2>

              </div>


              {historyError ? (

                <div className="account-error" role="alert">

                  {historyError}

                </div>

              ) : history.length === 0 ? (

                <p className="account-detail-note">

                  No action history available.

                </p>

              ) : (

                <div className="beneficiary-timeline">

                  {history.map((action) => (

                    <div
                      className="beneficiary-timeline-item"
                      key={action.id}
                    >

                      <div className="beneficiary-timeline-dot" />

                      <div className="beneficiary-timeline-content">

                        <div className="beneficiary-timeline-heading">

                          <strong>

                            {formatLabel(action.action)}

                          </strong>

                          <span
                            className={
                              `beneficiary-status ${
                                action.new_status.toLowerCase()
                              }`
                            }
                          >

                            {formatLabel(action.new_status)}

                          </span>

                        </div>

                        <small>

                          Performed by {action.performed_by}
                          {" · "}
                          {formatDateTime(action.created_at)}

                        </small>

                        {action.remarks && (

                          <p>{action.remarks}</p>

                        )}

                        <small>

                          {action.previous_status || "Initial"}
                          {" → "}
                          {action.new_status}

                        </small>

                      </div>

                    </div>

                  ))}

                </div>

              )}

            </article>

          </div>

        </>

      )}

    </section>

  );
}