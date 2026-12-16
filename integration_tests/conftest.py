import json
import os
import secrets
import urllib.error
import urllib.request

import pytest

USER_URL = os.getenv(
    "TEST_USER_SERVICE_URL",
    "http://127.0.0.1:8001",
)

EXPENSE_URL = os.getenv(
    "TEST_EXPENSE_SERVICE_URL",
    "http://127.0.0.1:8000",
)

GRPC_URL = os.getenv(
    "TEST_GRPC_URL",
    "127.0.0.1:50051",
)


def api_request(base_url, path, method="GET", payload=None, token=None):
    headers = {}

    if payload is not None:
        headers["Content-Type"] = "application/json"

    if token is not None:
        headers["Authorization"] = f"Bearer {token}"

    data = None

    if payload is not None:
        data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        base_url + path,
        data=data,
        headers=headers,
        method=method,
    )

    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            body = response.read()

            return (
                response.status,
                json.loads(body) if body else None,
            )

    except urllib.error.HTTPError as exc:
        body = exc.read()

        return (
            exc.code,
            json.loads(body) if body else None,
        )


@pytest.fixture(scope="session")
def api():
    return api_request


@pytest.fixture(scope="session")
def user_url():
    return USER_URL


@pytest.fixture(scope="session")
def expense_url():
    return EXPENSE_URL


@pytest.fixture(scope="session")
def grpc_url():
    return GRPC_URL


@pytest.fixture(scope="session")
def test_user():
    username = f"pytest_{secrets.token_hex(6)}"
    password = secrets.token_hex(16)

    status, user = api_request(
        USER_URL,
        "/register",
        method="POST",
        payload={
            "name": "Integration Test User",
            "username": username,
            "password": password,
        },
    )

    assert status == 201
    assert user["role"] == "user"

    status, login = api_request(
        USER_URL,
        "/login",
        method="POST",
        payload={
            "username": username,
            "password": password,
        },
    )

    assert status == 200
    assert login["access_token"]

    return {
        "id": user["id"],
        "username": username,
        "password": password,
        "token": login["access_token"],
    }


@pytest.fixture(scope="session")
def test_category(test_user):
    status, category = api_request(
        EXPENSE_URL,
        "/category",
        method="POST",
        payload={
            "name": f"Test Category {secrets.token_hex(4)}",
        },
        token=test_user["token"],
    )

    assert status == 201

    yield category

    api_request(
        EXPENSE_URL,
        f"/category/{category['id']}",
        method="DELETE",
        token=test_user["token"],
    )
