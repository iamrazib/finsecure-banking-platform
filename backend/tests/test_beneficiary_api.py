import os

import pytest

from fastapi.testclient import TestClient

from sqlalchemy import select, delete

from app.main import app

from app.core.config import settings

from app.db.session import SessionLocal

from app.models import (
    Account,
    Beneficiary,
    BeneficiaryAction
)


BASE_URL = "/api/v1/beneficiaries"


# ------------------------------------------------
# Test authentication fixtures
# ------------------------------------------------

@pytest.fixture
def client():

    if settings.APP_ENV != "development":

        pytest.fail(
            "Beneficiary tests require development mode"
        )

    with TestClient(

        app,

        base_url=settings.BACKEND_ORIGIN

    ) as test_client:

        test_client.headers.update({

            "Origin": settings.BACKEND_ORIGIN

        })

        yield test_client


@pytest.fixture
def maker_headers(client):

    password = os.getenv(
        "FINSECURE_TEST_MAKER_PASSWORD"
    )

    if not password:

        pytest.skip(
            "Development maker password not configured"
        )

    response = client.post(

        "/api/v1/auth/login",

        json={
            "username": "maker",
            "password": password
        }

    )

    assert response.status_code == 200

    try:

        yield {

            "Authorization":
                f"Bearer {response.json()['access_token']}"

        }

    finally:

        client.post("/api/v1/auth/logout")


@pytest.fixture
def checker_client():

    password = os.getenv(
        "FINSECURE_TEST_CHECKER_PASSWORD"
    )

    if not password:

        pytest.skip(
            "Development checker password not configured"
        )

    if settings.APP_ENV != "development":

        pytest.fail(
            "Beneficiary tests require development mode"
        )

    with TestClient(

        app,

        base_url=settings.BACKEND_ORIGIN

    ) as test_client:

        test_client.headers.update({

            "Origin": settings.BACKEND_ORIGIN

        })

        response = test_client.post(

            "/api/v1/auth/login",

            json={

                "username": "checker",

                "password": password

            }

        )

        assert response.status_code == 200

        test_client.headers.update({

            "Authorization":
                f"Bearer {response.json()['access_token']}"

        })

        try:

            yield test_client

        finally:

            test_client.post("/api/v1/auth/logout")


@pytest.fixture
def account_ids():

    with SessionLocal() as db:

        records = db.execute(

            select(
                Account.account_number,
                Account.id
            ).where(

                Account.account_number.in_([

                    "DEMO-100001",

                    "DEMO-100002",

                    "DEMO-100003",

                    "DEMO-100004"

                ])

            )

        ).all()

        result = dict(records)

        assert len(result) == 4

        return result


@pytest.fixture
def seeded_beneficiary_id(account_ids):

    with SessionLocal() as db:

        beneficiary = db.scalar(

            select(Beneficiary).where(

                Beneficiary.source_account_id
                == account_ids["DEMO-100001"],

                Beneficiary.destination_account_id
                == account_ids["DEMO-100003"]

            )

        )

        assert beneficiary is not None

        return beneficiary.id


# ------------------------------------------------
# Temporary beneficiary fixture
# ------------------------------------------------

@pytest.fixture
def temporary_beneficiary(
    client,
    maker_headers,
    account_ids
):

    source_id = account_ids["DEMO-100003"]

    destination_id = account_ids["DEMO-100002"]

    # Never delete or overwrite an existing beneficiary.

    with SessionLocal() as db:

        existing = db.scalar(

            select(Beneficiary).where(

                Beneficiary.source_account_id
                == source_id,

                Beneficiary.destination_account_id
                == destination_id

            )

        )

        assert existing is None, (

            "Temporary test account pair already exists. "
            "Use an isolated development database."

        )

    response = client.post(

        BASE_URL,

        headers=maker_headers,

        json={

            "source_account_id": source_id,

            "destination_account_number":
                "DEMO-100002",

            "nickname":
                "PYTEST_TEMP_BENEFICIARY"

        }

    )

    assert response.status_code == 201, response.text

    data = response.json()

    beneficiary_id = data["id"]

    try:

        assert data["status"] == "PENDING"

        assert data["created_by"] == "maker"

        yield data

    finally:

        # Test-only cleanup.
        # Delete only the record created by this fixture.

        with SessionLocal() as db:

            try:

                beneficiary = db.get(
                    Beneficiary,
                    beneficiary_id
                )

                if (

                    beneficiary is not None

                    and beneficiary.source_account_id
                    == source_id

                    and beneficiary.destination_account_id
                    == destination_id

                    and beneficiary.nickname
                    == "PYTEST_TEMP_BENEFICIARY"

                ):

                    db.execute(

                        delete(BeneficiaryAction).where(

                            BeneficiaryAction.beneficiary_id
                            == beneficiary_id

                        )

                    )

                    db.delete(beneficiary)

                    db.commit()

            except Exception:

                db.rollback()

                raise


# ------------------------------------------------
# Authentication and read-only tests
# ------------------------------------------------

def test_unauthenticated_beneficiary_access(client):

    response = client.get(BASE_URL)

    assert response.status_code == 401


def test_maker_beneficiary_list(
    client,
    maker_headers
):

    response = client.get(

        BASE_URL,

        headers=maker_headers

    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_records"] >= 3


def test_beneficiary_summary(
    client,
    maker_headers
):

    response = client.get(

        f"{BASE_URL}/summary",

        headers=maker_headers

    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_beneficiaries"] >= 3

    assert data["total_beneficiaries"] == (

        data["active_beneficiaries"]

        + data["pending_beneficiaries"]

        + data["rejected_beneficiaries"]

        + data["inactive_beneficiaries"]

    )


def test_beneficiary_search(
    client,
    maker_headers
):

    response = client.get(

        BASE_URL,

        params={"search": "Demo Supplier A"},

        headers=maker_headers

    )

    assert response.status_code == 200

    assert response.json()["total_records"] == 1


def test_beneficiary_status_filter(
    client,
    maker_headers
):

    response = client.get(

        BASE_URL,

        params={"status": "ACTIVE"},

        headers=maker_headers

    )

    assert response.status_code == 200

    assert all(

        item["status"] == "ACTIVE"

        for item in response.json()["items"]

    )


def test_beneficiary_details(
    client,
    maker_headers,
    seeded_beneficiary_id
):

    response = client.get(

        f"{BASE_URL}/{seeded_beneficiary_id}",

        headers=maker_headers

    )

    assert response.status_code == 200

    data = response.json()

    assert data["nickname"] == "Demo Supplier A"

    assert data["can_approve"] is False

    assert "destination_balance" not in data

    assert "customer_number" not in data


def test_beneficiary_history(
    client,
    maker_headers,
    seeded_beneficiary_id
):

    response = client.get(

        f"{BASE_URL}/{seeded_beneficiary_id}/history",

        headers=maker_headers

    )

    assert response.status_code == 200

    actions = response.json()

    assert actions[0]["action"] == "CREATED"

    assert actions[0]["performed_by"] == "maker"


def test_maker_pending_queue_denied(
    client,
    maker_headers
):

    response = client.get(

        f"{BASE_URL}/pending",

        headers=maker_headers

    )

    assert response.status_code == 403


def test_checker_pending_queue(checker_client):

    response = checker_client.get(
        f"{BASE_URL}/pending"
    )

    assert response.status_code == 200

    assert all(

        item["status"] == "PENDING"

        and item["can_approve"] is True

        for item in response.json()["items"]

    )


# ------------------------------------------------
# Registration validation tests
# ------------------------------------------------

def test_duplicate_beneficiary(
    client,
    maker_headers,
    account_ids
):

    response = client.post(

        BASE_URL,

        headers=maker_headers,

        json={

            "source_account_id":
                account_ids["DEMO-100001"],

            "destination_account_number":
                "DEMO-100003",

            "nickname": "Duplicate Test"

        }

    )

    assert response.status_code == 409


def test_same_source_and_destination(
    client,
    maker_headers,
    account_ids
):

    response = client.post(

        BASE_URL,

        headers=maker_headers,

        json={

            "source_account_id":
                account_ids["DEMO-100001"],

            "destination_account_number":
                "DEMO-100001"

        }

    )

    assert response.status_code == 400


def test_restricted_source_account(
    client,
    maker_headers,
    account_ids
):

    response = client.post(

        BASE_URL,

        headers=maker_headers,

        json={

            "source_account_id":
                account_ids["DEMO-100004"],

            "destination_account_number":
                "DEMO-100001"

        }

    )

    assert response.status_code == 404


def test_invalid_destination_account(
    client,
    maker_headers,
    account_ids
):

    response = client.post(

        BASE_URL,

        headers=maker_headers,

        json={

            "source_account_id":
                account_ids["DEMO-100001"],

            "destination_account_number":
                "INVALID-DEMO-ACCOUNT"

        }

    )

    assert response.status_code == 400


def test_checker_registration_denied(
    checker_client,
    account_ids
):

    response = checker_client.post(

        BASE_URL,

        json={

            "source_account_id":
                account_ids["DEMO-100001"],

            "destination_account_number":
                "DEMO-100002"

        }

    )

    assert response.status_code == 403


# ------------------------------------------------
# Maker-checker lifecycle tests
# ------------------------------------------------

def test_create_beneficiary(
    temporary_beneficiary
):

    data = temporary_beneficiary

    assert data["status"] == "PENDING"

    assert data["reviewed_by"] is None

    assert data["can_approve"] is False


def test_maker_approval_denied(
    client,
    maker_headers,
    temporary_beneficiary
):

    beneficiary_id = temporary_beneficiary["id"]

    response = client.post(

        f"{BASE_URL}/{beneficiary_id}/approve",

        headers=maker_headers,

        json={"remarks": "Invalid maker approval"}

    )

    assert response.status_code == 403


def test_checker_approval_lifecycle(
    checker_client,
    temporary_beneficiary
):

    beneficiary_id = temporary_beneficiary["id"]

    response = checker_client.post(

        f"{BASE_URL}/{beneficiary_id}/approve",

        json={"remarks": "Pytest approval"}

    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "ACTIVE"

    assert data["reviewed_by"] == "checker"

    # Repeat approval must fail.

    second = checker_client.post(

        f"{BASE_URL}/{beneficiary_id}/approve",

        json={"remarks": "Duplicate approval"}

    )

    assert second.status_code == 409

    history = checker_client.get(

        f"{BASE_URL}/{beneficiary_id}/history"

    )

    assert history.status_code == 200

    assert [

        item["action"]

        for item in history.json()

    ] == ["CREATED", "APPROVED"]


def test_checker_rejection_lifecycle(
    checker_client,
    temporary_beneficiary
):

    beneficiary_id = temporary_beneficiary["id"]

    response = checker_client.post(

        f"{BASE_URL}/{beneficiary_id}/reject",

        json={"remarks": "Pytest rejection"}

    )

    assert response.status_code == 200

    assert response.json()["status"] == "REJECTED"

    approval = checker_client.post(

        f"{BASE_URL}/{beneficiary_id}/approve",

        json={"remarks": "Invalid approval"}

    )

    assert approval.status_code == 409

    history = checker_client.get(

        f"{BASE_URL}/{beneficiary_id}/history"

    )

    assert history.status_code == 200

    assert [

        item["action"]

        for item in history.json()

    ] == ["CREATED", "REJECTED"]


def test_checker_deactivation_lifecycle(
    checker_client,
    temporary_beneficiary
):

    beneficiary_id = temporary_beneficiary["id"]

    approval = checker_client.post(

        f"{BASE_URL}/{beneficiary_id}/approve",

        json={"remarks": "Pytest approval"}

    )

    assert approval.status_code == 200

    response = checker_client.post(

        f"{BASE_URL}/{beneficiary_id}/deactivate",

        json={"remarks": "Pytest deactivation"}

    )

    assert response.status_code == 200

    assert response.json()["status"] == "INACTIVE"

    history = checker_client.get(

        f"{BASE_URL}/{beneficiary_id}/history"

    )

    assert history.status_code == 200

    assert [

        item["action"]

        for item in history.json()

    ] == [

        "CREATED",

        "APPROVED",

        "DEACTIVATED"

    ]


def test_pending_beneficiary_deactivation_denied(
    checker_client,
    temporary_beneficiary
):

    beneficiary_id = temporary_beneficiary["id"]

    response = checker_client.post(

        f"{BASE_URL}/{beneficiary_id}/deactivate",

        json={"remarks": "Invalid deactivation"}

    )

    assert response.status_code == 409


def test_rejection_requires_remarks(
    checker_client,
    temporary_beneficiary
):

    beneficiary_id = temporary_beneficiary["id"]

    response = checker_client.post(

        f"{BASE_URL}/{beneficiary_id}/reject",

        json={"remarks": "   "}

    )

    assert response.status_code == 422


# ------------------------------------------------
# Request validation
# ------------------------------------------------

@pytest.mark.parametrize(

    "params",

    [

        {"page": 0},

        {"page_size": 101},

        {"status": "INVALID"}

    ]

)
def test_invalid_beneficiary_filters(

    client,

    maker_headers,

    params

):

    response = client.get(

        BASE_URL,

        headers=maker_headers,

        params=params

    )

    assert response.status_code == 422