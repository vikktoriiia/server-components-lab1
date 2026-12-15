import pytest
from marshmallow import ValidationError

from schemas import (
    LoginSchema,
    RegisterSchema,
    RoleUpdateSchema,
    UserSchema,
)


def valid_registration():
    return {
        "name": "Test User",
        "username": "test_user",
        "password": "TestPassword123!",
    }


def test_valid_registration():
    data = RegisterSchema().load(valid_registration())

    assert data["username"] == "test_user"
    assert data["name"] == "Test User"


def test_username_normalization():
    data = valid_registration()
    data["username"] = "  TEST_USER  "

    result = RegisterSchema().load(data)

    assert result["username"] == "test_user"


@pytest.mark.parametrize(
    "password",
    [
        "",
        "123",
        "a" * 129,
        12345678,
        None,
    ],
)
def test_invalid_password(password):
    data = valid_registration()
    data["password"] = password

    with pytest.raises(ValidationError):
        RegisterSchema().load(data)


@pytest.mark.parametrize(
    "username",
    [
        "",
        "ab",
        "invalid username",
        "user!",
        "a" * 101,
        12345,
    ],
)
def test_invalid_username(username):
    data = valid_registration()
    data["username"] = username

    with pytest.raises(ValidationError):
        RegisterSchema().load(data)


@pytest.mark.parametrize("role", ["admin", "auditor", "user"])
def test_registration_rejects_client_role(role):
    data = valid_registration()
    data["role"] = role

    with pytest.raises(ValidationError):
        RegisterSchema().load(data)


@pytest.mark.parametrize("role", ["user", "auditor", "admin"])
def test_valid_role(role):
    data = RoleUpdateSchema().load({"role": role})

    assert data["role"] == role


def test_invalid_role():
    with pytest.raises(ValidationError):
        RoleUpdateSchema().load({"role": "superuser"})


def test_valid_login():
    data = LoginSchema().load(
        {
            "username": "test_user",
            "password": "TestPassword123!",
        }
    )

    assert data["username"] == "test_user"


def test_login_requires_password():
    with pytest.raises(ValidationError):
        LoginSchema().load(
            {
                "username": "test_user",
            }
        )


def test_password_hash_not_exposed():
    assert "password_hash" not in UserSchema().fields


def test_plain_password_not_exposed():
    assert "password" not in UserSchema().fields
