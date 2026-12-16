import {
  useEffect,
  useRef,
  useState,
} from "react";

import type { FormEvent } from "react";

import {
  Link,
  useNavigate,
} from "react-router-dom";

import {
  ArrowLeft,
  Landmark,
  ShieldCheck,
  LoaderCircle,
  CircleAlert,
  Send,
} from "lucide-react";

import { getAccounts } from "../api/accountApi";

import {
  createBeneficiary,
} from "../api/beneficiaryApi";

import {
  getApiErrorMessage,
} from "../api/apiError";

import {
  formatMoney,
} from "../utils/formatters";

import type { Account } from "../types/account";

import "../styles/accounts.css";
import "../styles/beneficiaries.css";


export default function AddBeneficiary() {

  const navigate = useNavigate();

  const submittingRef = useRef(false);

  const [accounts, setAccounts] =
    useState<Account[]>([]);

  const [sourceAccountId, setSourceAccountId] =
    useState("");

  const [destination, setDestination] =
    useState("");

  const [nickname, setNickname] =
    useState("");

  const [loading, setLoading] = useState(true);

  const [submitting, setSubmitting] =
    useState(false);

  const [error, setError] = useState("");

  const [accountError, setAccountError] =
    useState("");

  const [confirming, setConfirming] =
    useState(false);


  useEffect(() => {

    const controller = new AbortController();

    async function loadAccounts() {

      try {

        let page = 1;

        const eligibleAccounts: Account[] = [];

        while (!controller.signal.aborted) {

          const response = await getAccounts(
            {
              page,
              page_size: 100,
              status: "ACTIVE",
            },
            controller.signal
          );

          eligibleAccounts.push(
            ...response.items.filter(
              (account) =>
                account.access.can_debit
            )
          );

          if (page >= response.total_pages) {
            break;
          }

          page += 1;
        }

        if (!controller.signal.aborted) {
          setAccounts(eligibleAccounts);
        }

      } catch (err: unknown) {

        if (!controller.signal.aborted) {

          setAccountError(
            getApiErrorMessage(err)
          );
        }

      } finally {

        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    void loadAccounts();

    return () => controller.abort();

  }, []);


  const selectedAccount = accounts.find(

    (account) =>
      account.id === Number(sourceAccountId)

  );


  function validateForm(
    event: FormEvent<HTMLFormElement>
  ) {

    event.preventDefault();

    setError("");

    if (!selectedAccount) {

      setError("Please select a valid source account.");

      return;
    }

    if (!destination.trim()) {

      setError("Destination account number is required.");

      return;
    }

    if (
      selectedAccount.account_number.toUpperCase()
      === destination.trim().toUpperCase()
    ) {

      setError(
        "Source and destination accounts must be different."
      );

      return;
    }

    setConfirming(true);
  }


  async function submitBeneficiary() {

    if (submittingRef.current || !selectedAccount) {
      return;
    }

    submittingRef.current = true;

    setSubmitting(true);
    setError("");

    try {

      const result = await createBeneficiary({

        source_account_id: selectedAccount.id,

        destination_account_number:
          destination.trim().toUpperCase(),

        nickname: nickname.trim() || undefined,

      });

      navigate(
        `/beneficiaries/${result.id}`,
        {
          replace: true,
          state: {
            message:
              "Beneficiary submitted successfully for approval.",
          },
        }
      );

    } catch (err: unknown) {

      setError(getApiErrorMessage(err));

      setConfirming(false);

    } finally {

      submittingRef.current = false;

      setSubmitting(false);
    }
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

      </div>


      <article className="account-panel beneficiary-form-panel">

        <div className="workspace-heading">

          <h1>Add Beneficiary</h1>

          <p>
            Register a beneficiary for internal bank transfers.
          </p>

        </div>


        {loading ? (

          <div className="account-empty-state">

            <LoaderCircle
              size={35}
              className="spinner"
            />

            <p>Loading eligible source accounts...</p>

          </div>

        ) : accountError ? (

          <div className="account-error" role="alert">

            <CircleAlert size={18} />

            {accountError}

          </div>

        ) : accounts.length === 0 ? (

          <div className="account-empty-state">

            <CircleAlert size={36} />

            <h3>No eligible source accounts</h3>

            <p>
              You do not have debit access to an active account.
            </p>

          </div>

        ) : (

          <>

            {error && (

              <div className="account-error" role="alert">

                <CircleAlert size={18} />

                {error}

              </div>

            )}


            <form
              className="beneficiary-form"
              onSubmit={validateForm}
            >

              <div className="beneficiary-field">

                <label>Transfer Type</label>

                <div className="beneficiary-readonly">

                  <Landmark size={20} />

                  Internal Bank Transfer

                </div>

              </div>


              <fieldset disabled={submitting || confirming}>

                <div className="beneficiary-field">

                  <label htmlFor="source-account">

                    Source Account *

                  </label>

                  <select
                    id="source-account"
                    required
                    value={sourceAccountId}
                    onChange={(event) =>
                      setSourceAccountId(event.target.value)
                    }
                  >

                    <option value="">
                      Select source account
                    </option>

                    {accounts.map((account) => (

                      <option
                        key={account.id}
                        value={account.id}
                      >

                        {account.account_number}
                        {" — "}
                        {account.account_title}

                      </option>

                    ))}

                  </select>

                  {selectedAccount && (

                    <small>

                      Available balance:{" "}

                      {formatMoney(
                        selectedAccount.available_balance,
                        selectedAccount.currency
                      )}

                    </small>

                  )}

                </div>


                <div className="beneficiary-field">

                  <label htmlFor="destination">

                    Destination Account Number *

                  </label>

                  <input
                    id="destination"
                    type="text"
                    required
                    maxLength={30}
                    autoComplete="off"
                    placeholder="Enter destination account number"
                    value={destination}
                    onChange={(event) =>
                      setDestination(event.target.value)
                    }
                  />

                </div>


                <div className="beneficiary-field">

                  <label htmlFor="nickname">

                    Beneficiary Nickname

                  </label>

                  <input
                    id="nickname"
                    type="text"
                    maxLength={100}
                    placeholder="Optional nickname"
                    value={nickname}
                    onChange={(event) =>
                      setNickname(event.target.value)
                    }
                  />

                </div>

              </fieldset>


              <div className="beneficiary-security-note">

                <ShieldCheck size={25} />

                <div>

                  <strong>Authorization required</strong>

                  <p>

                    The beneficiary must be approved by an
                    authorized checker before it can be used
                    for fund transfers.

                  </p>

                </div>

              </div>


              {!confirming && (

                <div className="beneficiary-form-actions">

                  <Link
                    to="/beneficiaries"
                    className="account-button secondary"
                  >
                    Cancel
                  </Link>

                  <button
                    type="submit"
                    className="account-button primary"
                    disabled={submitting}
                  >

                    <Send size={17} />

                    Review Submission

                  </button>

                </div>

              )}

            </form>


            {confirming && (

              <section
                className="beneficiary-confirmation"
                aria-label="Confirm beneficiary registration"
              >

                <h3>Confirm Beneficiary Registration</h3>

                <div className="account-detail-row">

                  <span>Source Account</span>

                  <strong>
                    {selectedAccount?.account_number}
                  </strong>

                </div>

                <div className="account-detail-row">

                  <span>Destination Account</span>

                  <strong>
                    {destination.trim().toUpperCase()}
                  </strong>

                </div>

                <div className="account-detail-row">

                  <span>Nickname</span>

                  <strong>{nickname.trim() || "—"}</strong>

                </div>

                <p>

                  Verify the account numbers before submitting.

                </p>

                <div className="beneficiary-form-actions">

                  <button
                    type="button"
                    className="account-button secondary"
                    disabled={submitting}
                    onClick={() => setConfirming(false)}
                  >
                    Edit
                  </button>

                  <button
                    type="button"
                    className="account-button primary"
                    disabled={submitting}
                    onClick={() => void submitBeneficiary()}
                  >

                    {submitting && (

                      <LoaderCircle
                        size={17}
                        className="spinner"
                      />

                    )}

                    {submitting
                      ? "Submitting..."
                      : "Submit for Approval"}

                  </button>

                </div>

              </section>

            )}

          </>

        )}

      </article>

    </section>
  );
}