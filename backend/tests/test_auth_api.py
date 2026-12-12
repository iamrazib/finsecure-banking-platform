import os

import pytest

from fastapi.testclient import TestClient

from app.main import app

from app.core.config import settings


@pytest.fixture
def client():

    if settings.APP_ENV != "development":

        pytest.fail(
            "Authentication tests require development mode"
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
def maker_credentials():

    password = os.getenv(
        "FINSECURE_TEST_MAKER_PASSWORD"
    )

    if not password:

        pytest.skip(
            "Development maker password not configured"
        )

    return {

        "username": "maker",

        "password": password

    }


def test_health_check(client):

    response = client.get("/health/live")

    assert response.status_code == 200

    assert response.json()["status"] == "healthy"


def test_database_health(client):

    response = client.get("/health/ready")

    assert response.status_code == 200

    assert response.json()["database"] == "connected"


def test_unauthenticated_access(client):

    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_untrusted_origin(client):

    response = client.post(

        "/api/v1/auth/login",

        json={

            "username": "maker",

            "password": "NotUsed"

        },

        headers={

            "Origin": "https://untrusted.example"

        }

    )

    assert response.status_code == 403


def test_maker_authentication_flow(

    client,

    maker_credentials

):

    try:

        # Login

        login = client.post(

            "/api/v1/auth/login",

            json=maker_credentials

        )

        assert login.status_code == 200

        login_data = login.json()

        assert "MAKER" in login_data["user"]["roles"]

        assert "access_token" in login_data

        assert settings.REFRESH_COOKIE_NAME in client.cookies

        access_token = login_data["access_token"]

        headers = {

            "Authorization": f"Bearer {access_token}"

        }


        # User profile

        profile = client.get(

            "/api/v1/auth/me",

            headers=headers

        )

        assert profile.status_code == 200

        assert profile.json()["username"] == "maker"


        # Maker permission

        maker = client.get(

            "/api/v1/access-test/maker",

            headers=headers

        )

        assert maker.status_code == 200


        # Checker permission must be denied

        checker = client.get(

            "/api/v1/access-test/checker",

            headers=headers

        )

        assert checker.status_code == 403


        # Refresh token rotation

        previous_refresh_token = client.cookies.get(
            settings.REFRESH_COOKIE_NAME
        )

        refresh = client.post(
            "/api/v1/auth/refresh"
        )

        assert refresh.status_code == 200

        new_access_token = refresh.json()["access_token"]

        assert new_access_token != access_token

        assert client.cookies.get(
            settings.REFRESH_COOKIE_NAME
        ) != previous_refresh_token


        # Logout

        logout = client.post("/api/v1/auth/logout")

        assert logout.status_code == 200


        # Revoked session must deny access

        profile_after_logout = client.get(

            "/api/v1/auth/me",

            headers={

                "Authorization": (
                    f"Bearer {new_access_token}"
                )

            }

        )

        assert profile_after_logout.status_code == 401


    finally:

        # Clean up the current test session if possible.

        client.post("/api/v1/auth/logout")