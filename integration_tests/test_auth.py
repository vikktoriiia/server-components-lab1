def test_user_profile(api, user_url, test_user):
    status, profile = api(
        user_url,
        f"/user/{test_user['id']}",
        token=test_user["token"],
    )

    assert status == 200
    assert profile["id"] == test_user["id"]
    assert profile["role"] == "user"
    assert "password_hash" not in profile


def test_login_with_wrong_password(api, user_url, test_user):
    status, _ = api(
        user_url,
        "/login",
        method="POST",
        payload={
            "username": test_user["username"],
            "password": "IncorrectPassword123!",
        },
    )

    assert status == 401


def test_users_without_token(api, user_url):
    status, _ = api(
        user_url,
        "/users",
    )

    assert status == 401


def test_regular_user_cannot_list_users(api, user_url, test_user):
    status, _ = api(
        user_url,
        "/users",
        token=test_user["token"],
    )

    assert status == 403


def test_expense_service_without_token(api, expense_url):
    status, _ = api(
        expense_url,
        "/currency",
    )

    assert status == 401


def test_expense_service_with_invalid_token(api, expense_url):
    status, _ = api(
        expense_url,
        "/currency",
        token="invalid_token",
    )

    assert status == 401


def test_expense_service_with_valid_token(
    api,
    expense_url,
    test_user,
):
    status, currencies = api(
        expense_url,
        "/currency",
        token=test_user["token"],
    )

    assert status == 200
    assert any(item["code"] == "UAH" for item in currencies)
