import {
  useEffect,
  useState,
} from "react";

import {
  Link,
  useParams,
} from "react-router-dom";

import {
  ArrowLeft,
  Wallet,
  Building2,
  Landmark,
  ShieldCheck,
  Banknote,
  CircleCheck,
  CircleX,
  CircleAlert,
  LoaderCircle,
  RefreshCw,
} from "lucide-react";

import { getAccountDetails } from "../api/accountApi";

import {
  getApiErrorMessage,
} from "../api/apiError";

import {
  formatMoney,
  formatLabel,
  formatDateTime,
} from "../utils/formatters";

import type {
  AccountDetails as AccountDetailsData,
} from "../types/account";

import "../styles/accounts.css";


function DetailRow({
  label,
  value,
}: {
  label: string;
  value: string | number;
}) {

  return (

    <div className="account-detail-row">

      <span>{label}</span>

      <strong>{value}</strong>

    </div>
  );
}


export default function AccountDetails() {

  const { accountId } = useParams<{
    accountId: string;
  }>();


  const id = Number(accountId);

  const validId =
    /^[1-9]\d*$/.test(accountId ?? "") &&
    Number.isSafeInteger(id);


  const [account, setAccount] =
    useState<AccountDetailsData | null>(null);

  const [loading, setLoading] =
    useState(true);

  const [error, setError] =
    useState("");

  const [refreshCount, setRefreshCount] =
    useState(0);


  useEffect(() => {

    if (!validId) return;

    const controller = new AbortController();

    getAccountDetails(id, controller.signal)

      .then((data) => {

        if (!controller.signal.aborted) {

          setAccount(data);
        }
      })

      .catch((err: unknown) => {

        if (!controller.signal.aborted) {

          setError(
            getApiErrorMessage(err)
          );
        }
      })

      .finally(() => {

        if (!controller.signal.aborted) {

          setLoading(false);
        }
      });

    return () => controller.abort();

  }, [id, validId, refreshCount]);


  function refreshDetails() {

    setLoading(true);

    setError("");

    setAccount(null);

    setRefreshCount(
      (previous) => previous + 1
    );
  }


  if (!validId) {

    return (

      <div className="account-empty-state">

        <CircleAlert size={42} />

        <h2>Invalid account reference</h2>

        <Link
          to="/accounts"
          className="account-button primary"
        >
          Back to Accounts
        </Link>

      </div>
    );
  }


  return (

    <section className="accounts-page">

      <div className="account-details-toolbar">

        <Link
          to="/accounts"
          className="account-back-link"
        >

          <ArrowLeft size={19} />

          Back to Accounts

        </Link>


        <button
          type="button"
          className="account-button secondary"
          onClick={refreshDetails}
          disabled={loading}
        >

          <RefreshCw
            size={17}
            className={
              loading ? "spinner" : ""
            }
          />

          Refresh

        </button>

      </div>


      {loading ? (

        <div
          className="account-panel account-empty-state"
          role="status"
        >

          <LoaderCircle
            size={38}
            className="spinner"
          />

          <p>Loading account information...</p>

        </div>

      ) : error || !account ? (

        <div
          className="account-panel account-empty-state"
          role="alert"
        >

          <CircleAlert size={44} />

          <h2>Account unavailable</h2>

          <p>
            {error || "Account information unavailable."}
          </p>

          <Link
            to="/accounts"
            className="account-button primary"
          >
            Back to Accounts
          </Link>

        </div>

      ) : (

        <>

          {/* Account balance overview */}

          <div className="account-hero">

            <div className="account-hero-heading">

              <div>

                <span
                  className="account-hero-label"
                >

                  {account.account_type}
                  {" ACCOUNT · "}
                  {account.currency}

                </span>

                <h1>
                  {account.account_number}
                </h1>

                <p>
                  {account.account_title}
                </p>

              </div>

              <div
                className="account-hero-right"
              >

                <Wallet size={36} />

                <span
                  className={
                    "account-status " +
                    account.status.toLowerCase()
                  }
                >

                  {formatLabel(account.status)}

                </span>

              </div>

            </div>


            <div className="account-hero-balance">

              <span>Available Balance</span>

              <h2>

                {formatMoney(
                  account.available_balance,
                  account.currency
                )}

              </h2>

            </div>


            <div className="account-hero-bottom">

              <div>

                <span>Ledger Balance</span>

                <strong>

                  {formatMoney(
                    account.balance,
                    account.currency
                  )}

                </strong>

              </div>

              <div>

                <span>Hold Amount</span>

                <strong>

                  {formatMoney(
                    account.hold_amount,
                    account.currency
                  )}

                </strong>

              </div>

            </div>

          </div>


          <div className="account-details-grid">

            {/* Customer information */}

            <article className="account-panel">

              <div
                className="account-panel-heading"
              >

                <Building2 size={22} />

                <h2>Customer Information</h2>

              </div>

              <DetailRow
                label="Customer Number"
                value={account.customer_number}
              />

              <DetailRow
                label="Customer Name"
                value={account.customer_name}
              />

              <DetailRow
                label="Customer Type"
                value={
                  formatLabel(account.customer_type)
                }
              />

            </article>


            {/* Branch information */}

            <article className="account-panel">

              <div
                className="account-panel-heading"
              >

                <Landmark size={22} />

                <h2>Branch Information</h2>

              </div>

              <DetailRow
                label="Branch Code"
                value={account.branch_code}
              />

              <DetailRow
                label="Branch Name"
                value={account.branch_name}
              />

              <DetailRow
                label="Currency"
                value={account.currency}
              />

            </article>


            {/* Configured transaction limits */}

            <article className="account-panel">

              <div
                className="account-panel-heading"
              >

                <Banknote size={22} />

                <h2>Transaction Limits</h2>

              </div>

              {account.transaction_limit ? (

                <>

                  <DetailRow
                    label="Per Transaction"
                    value={formatMoney(
                      account.transaction_limit
                        .per_transaction_limit,
                      account.currency
                    )}
                  />

                  <DetailRow
                    label="Daily Limit"
                    value={formatMoney(
                      account.transaction_limit
                        .daily_limit,
                      account.currency
                    )}
                  />

                  <DetailRow
                    label="Limit Status"
                    value={
                      account.transaction_limit.is_active
                        ? "Active"
                        : "Inactive"
                    }
                  />

                  <p className="account-detail-note">

                    These are configured limits.
                    Remaining daily allowance will
                    depend on transaction utilization.

                  </p>

                </>

              ) : (

                <p className="account-detail-note">

                  No transaction limit has
                  been configured for this account.

                </p>

              )}

            </article>


            {/* Effective account privileges */}

            <article className="account-panel">

              <div
                className="account-panel-heading"
              >

                <ShieldCheck size={22} />

                <h2>Your Account Privileges</h2>

              </div>

              {[

                {
                  label: "View Account",
                  allowed: account.access.can_view,
                },

                {
                  label: "Initiate Debit",
                  allowed: account.access.can_debit,
                },

                {
                  label: "Approve Transaction",
                  allowed: account.access.can_approve,
                },

              ].map((permission) => (

                <div
                  className="account-privilege-row"
                  key={permission.label}
                >

                  {permission.allowed

                    ? <CircleCheck
                        size={20}
                        className="permission-allowed"
                      />

                    : <CircleX
                        size={20}
                        className="permission-denied"
                      />

                  }

                  <span>{permission.label}</span>

                  <strong
                    className={
                      permission.allowed
                        ? "permission-allowed"
                        : "permission-denied"
                    }
                  >

                    {permission.allowed
                      ? "Allowed"
                      : "Denied"}

                  </strong>

                </div>

              ))}

              <p className="account-detail-note">

                Transaction execution also requires
                valid account status, sufficient balance,
                applicable limits and authorization.

              </p>

            </article>


            {/* Record information */}

            <article
              className="account-panel account-full-width"
            >

              <div
                className="account-panel-heading"
              >

                <Wallet size={22} />

                <h2>Account Record Information</h2>

              </div>

              <DetailRow
                label="Account Type"
                value={
                  formatLabel(account.account_type)
                }
              />

              <DetailRow
                label="Created At (Dhaka Time)"
                value={
                  formatDateTime(account.created_at)
                }
              />

              <DetailRow
                label="Last Updated (Dhaka Time)"
                value={
                  formatDateTime(account.updated_at)
                }
              />

            </article>

          </div>

        </>
      )}

    </section>
  );
}