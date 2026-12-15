from datetime import timedelta

import pytest
from flask_jwt_extended import create_access_token, decode_token


@pytest.mark.parametrize(
    "endpoint",
    [
        "/users",
        "/user/1",
        "/category",
        "/currency",
        "/record/1",
        "/record?user_id=1",
    ],
)
def test_missing_token(client, endpoint):
    response = client.get(endpoint)

    assert response.status_code == 401
    assert response.get_json()["error"] == "unauthorized"


def test_invalid_token(client):
    response = client.get(
        "/users",
        headers={
            "Authorization": "Bearer invalid_token",
        },
    )

    assert response.status_code == 401


def test_expired_token(app, client, sample_data):
    user_id = sample_data["users"]["user"]["id"]

    with app.app_context():
        token = create_access_token(
            identity=str(user_id),
            additional_claims={"roles": ["user"]},
            expires_delta=timedelta(seconds=-1),
        )

    response = client.get(
        "/category",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    assert response.status_code == 401


@pytest.mark.parametrize("role", ["user", "auditor", "admin"])
def test_token_contains_identity_and_role(
    app,
    client,
    sample_data,
    role,
):
    user = sample_data["users"][role]

    response = client.post(
        "/login",
        json={
            "username": user["username"],
            "password": sample_data["password"],
        },
    )

    assert response.status_code == 200

    token = response.get_json()["access_token"]

    with app.app_context():
        payload = decode_token(token)

    assert payload["sub"] == str(user["id"])
    assert payload["roles"] == [role]
    assert payload["type"] == "access"
    assert payload["exp"] > payload["iat"]


def test_invalid_role_claim(app, client, sample_data):
    user_id = sample_data["users"]["user"]["id"]

    with app.app_context():
        token = create_access_token(
            identity=str(user_id),
            additional_claims={"roles": ["superuser"]},
        )

    response = client.get(
        "/category",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    assert response.status_code == 401


def test_missing_role_claim(app, client, sample_data):
    user_id = sample_data["users"]["user"]["id"]

    with app.app_context():
        token = create_access_token(
            identity=str(user_id),
        )

    response = client.get(
        "/category",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    assert response.status_code == 401


def test_unknown_user_token(app, client):
    with app.app_context():
        token = create_access_token(
            identity="999999",
            additional_claims={"roles": ["user"]},
        )

    response = client.get(
        "/category",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    assert response.status_code == 401
