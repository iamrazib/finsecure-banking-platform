import os

from decimal import Decimal

import pytest

from fastapi.testclient import TestClient

from sqlalchemy import select

from app.main import app

from app.core.config import settings

from app.db.session import SessionLocal

from app.models import Account


@pytest.fixture
def client():

    if settings.APP_ENV != "development":

        pytest.fail(
            "Account tests require development mode"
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


    token = response.json()["access_token"]


    try:

        yield {

            "Authorization": f"Bearer {token}"

        }

    finally:

        client.post("/api/v1/auth/logout")


@pytest.fixture
def account_ids():

    with SessionLocal() as db:

        records = db.execute(

            select(

                Account.account_number,

                Account.id

            )

            .where(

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


def test_unauthenticated_account_access(client):

    response = client.get(
        "/api/v1/accounts"
    )

    assert response.status_code == 401


def test_maker_account_list(

    client,

    maker_headers

):

    response = client.get(

        "/api/v1/accounts",

        headers=maker_headers

    )


    assert response.status_code == 200


    data = response.json()


    assert data["total_records"] == 3


    account_numbers = {

        item["account_number"]

        for item in data["items"]

    }


    assert account_numbers == {

        "DEMO-100001",

        "DEMO-100002",

        "DEMO-100003"

    }


    assert "DEMO-100004" not in account_numbers


def test_maker_account_summary(

    client,

    maker_headers

):

    response = client.get(

        "/api/v1/accounts/summary",

        headers=maker_headers

    )


    assert response.status_code == 200


    data = response.json()


    assert data["total_accounts"] == 3

    assert data["active_accounts"] == 3

    assert data["currency"] == "BDT"


    assert Decimal(

        data["total_available_balance"]

    ) == Decimal("4050000.00")


def test_authorized_account_details(

    client,

    maker_headers,

    account_ids

):

    account_id = account_ids["DEMO-100001"]


    response = client.get(

        f"/api/v1/accounts/{account_id}",

        headers=maker_headers

    )


    assert response.status_code == 200


    data = response.json()


    assert data["account_number"] == "DEMO-100001"

    assert data["customer_name"] == "Demo Trading Ltd."

    assert data["access"]["can_view"] is True

    assert data["access"]["can_debit"] is True

    assert data["access"]["can_approve"] is False


@pytest.mark.parametrize(

    "suffix",

    ["", "/limits", "/access"]

)
def test_restricted_account_access(

    client,

    maker_headers,

    account_ids,

    suffix

):

    account_id = account_ids["DEMO-100004"]


    response = client.get(

        f"/api/v1/accounts/{account_id}{suffix}",

        headers=maker_headers

    )


    assert response.status_code == 404


    assert response.json()["detail"] == (

        "Account not found"

    )


def test_account_search(

    client,

    maker_headers

):

    response = client.get(

        "/api/v1/accounts",

        params={"search": "Trading"},

        headers=maker_headers

    )


    assert response.status_code == 200

    assert response.json()["total_records"] == 2


def test_restricted_account_search(

    client,

    maker_headers

):

    response = client.get(

        "/api/v1/accounts",

        params={"search": "DEMO-100004"},

        headers=maker_headers

    )


    assert response.status_code == 200


    data = response.json()


    assert data["total_records"] == 0

    assert data["items"] == []


def test_account_type_filter(

    client,

    maker_headers

):

    response = client.get(

        "/api/v1/accounts",

        params={"account_type": "SAVINGS"},

        headers=maker_headers

    )


    assert response.status_code == 200


    data = response.json()


    assert data["total_records"] == 1

    assert data["items"][0]["account_number"] == (

        "DEMO-100003"

    )


def test_account_pagination(

    client,

    maker_headers

):

    first_page = client.get(

        "/api/v1/accounts",

        params={

            "page": 1,

            "page_size": 2

        },

        headers=maker_headers

    )


    second_page = client.get(

        "/api/v1/accounts",

        params={

            "page": 2,

            "page_size": 2

        },

        headers=maker_headers

    )


    assert first_page.status_code == 200

    assert second_page.status_code == 200


    first_data = first_page.json()

    second_data = second_page.json()


    assert len(first_data["items"]) == 2

    assert len(second_data["items"]) == 1

    assert first_data["total_records"] == 3

    assert first_data["total_pages"] == 2


    first_ids = {

        item["id"]

        for item in first_data["items"]

    }


    second_ids = {

        item["id"]

        for item in second_data["items"]

    }


    assert first_ids.isdisjoint(second_ids)


def test_account_transaction_limits(

    client,

    maker_headers,

    account_ids

):

    account_id = account_ids["DEMO-100001"]


    response = client.get(

        f"/api/v1/accounts/{account_id}/limits",

        headers=maker_headers

    )


    assert response.status_code == 200


    data = response.json()


    assert Decimal(

        data["per_transaction_limit"]

    ) == Decimal("500000.00")


    assert Decimal(

        data["daily_limit"]

    ) == Decimal("1500000.00")


    assert data["is_active"] is True


def test_maker_account_privileges(

    client,

    maker_headers,

    account_ids

):

    account_id = account_ids["DEMO-100001"]


    response = client.get(

        f"/api/v1/accounts/{account_id}/access",

        headers=maker_headers

    )


    assert response.status_code == 200


    data = response.json()


    assert data["can_view"] is True

    assert data["can_debit"] is True

    assert data["can_approve"] is False


@pytest.mark.parametrize(

    "params",

    [

        {"page": 0},

        {"page_size": 101},

        {"account_type": "INVALID"},

        {"status": "INVALID"}

    ]

)
def test_invalid_account_filters(

    client,

    maker_headers,

    params

):

    response = client.get(

        "/api/v1/accounts",

        params=params,

        headers=maker_headers

    )


    assert response.status_code == 422