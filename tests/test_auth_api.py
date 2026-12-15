import pytest

from auth import verify_password
from extensions import db
from models import User

PASSWORD = "TestPassword123!"


def registration_data():
    return {
        "name": "New User",
        "username": "new_user",
        "password": PASSWORD,
    }


def test_register_creates_regular_user(app, client):
    response = client.post(
        "/register",
        json=registration_data(),
    )

    assert response.status_code == 201

    data = response.get_json()

    assert data["role"] == "user"
    assert data["username"] == "new_user"
    assert data["default_currency"]["code"] == "UAH"
    assert "password" not in data
    assert "password_hash" not in data

    with app.app_context():
        user = db.session.get(User, data["id"])

        assert user.password_hash != PASSWORD
        assert user.password_hash.startswith("$argon2id$")
        assert verify_password(PASSWORD, user.password_hash)


def test_register_duplicate_username(client):
    first = client.post(
        "/register",
        json=registration_data(),
    )

    second = client.post(
        "/register",
        json=registration_data(),
    )

    assert first.status_code == 201
    assert second.status_code == 409


def test_register_cannot_assign_admin_role(client):
    data = registration_data()
    data["role"] = "admin"

    response = client.post("/register", json=data)

    assert response.status_code == 400


def test_register_invalid_currency(client):
    data = registration_data()
    data["default_currency_id"] = 999999

    response = client.post("/register", json=data)

    assert response.status_code == 404


def test_register_short_password(client):
    data = registration_data()
    data["password"] = "123"

    response = client.post("/register", json=data)

    assert response.status_code == 400


def test_register_requires_json(client):
    response = client.post("/register")

    assert response.status_code == 400


def test_register_and_login(client):
    registration = client.post(
        "/register",
        json=registration_data(),
    )

    assert registration.status_code == 201

    response = client.post(
        "/login",
        json={
            "username": "new_user",
            "password": PASSWORD,
        },
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["access_token"]
    assert data["token_type"] == "Bearer"
    assert data["user"]["role"] == "user"
    assert "password_hash" not in data["user"]


@pytest.mark.parametrize(
    "username,password",
    [
        ("regular_user", "WrongPassword"),
        ("nonexistent_user", PASSWORD),
    ],
)
def test_login_invalid_credentials(
    client,
    sample_data,
    username,
    password,
):
    response = client.post(
        "/login",
        json={
            "username": username,
            "password": password,
        },
    )

    assert response.status_code == 401
    assert "access_token" not in response.get_json()


def test_login_requires_password(client):
    response = client.post(
        "/login",
        json={"username": "regular_user"},
    )

    assert response.status_code == 400


def test_legacy_account_cannot_login(
    app,
    client,
    sample_data,
):
    with app.app_context():
        user = User(
            name="Legacy User",
            username="legacy_test",
            password_hash=None,
            role="user",
            default_currency_id=sample_data["currency_id"],
        )

        db.session.add(user)
        db.session.commit()

    response = client.post(
        "/login",
        json={
            "username": "legacy_test",
            "password": PASSWORD,
        },
    )

    assert response.status_code == 401
