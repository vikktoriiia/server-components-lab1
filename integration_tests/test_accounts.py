import secrets

import pytest


@pytest.fixture
def account(api, expense_url, test_user):
    status, currencies = api(
        expense_url,
        "/currency",
        token=test_user["token"],
    )

    assert status == 200

    currency = next(item for item in currencies if item["code"] == "UAH")

    status, account = api(
        expense_url,
        "/account",
        method="POST",
        payload={
            "name": f"Test Account {secrets.token_hex(4)}",
            "currency_id": currency["id"],
        },
        token=test_user["token"],
    )

    assert status == 201

    yield account

    api(
        expense_url,
        f"/account/{account['id']}",
        method="DELETE",
        token=test_user["token"],
    )


def test_create_account(account, test_user):
    assert account["id"] > 0
    assert account["user_id"] == test_user["id"]
    assert account["currency"]["code"] == "UAH"


def test_get_accounts(
    api,
    expense_url,
    test_user,
    account,
):
    status, accounts = api(
        expense_url,
        "/account",
        token=test_user["token"],
    )

    assert status == 200
    assert any(item["id"] == account["id"] for item in accounts)


def test_create_record_with_account(
    api,
    expense_url,
    test_user,
    test_category,
    account,
):
    status, record = api(
        expense_url,
        "/record",
        method="POST",
        payload={
            "user_id": test_user["id"],
            "category_id": test_category["id"],
            "account_id": account["id"],
            "amount": 250,
        },
        token=test_user["token"],
    )

    assert status == 201
    assert record["account_id"] == account["id"]
    assert record["currency_id"] == account["currency_id"]


def test_filter_records_by_account(
    api,
    expense_url,
    test_user,
    test_category,
    account,
):
    status, record = api(
        expense_url,
        "/record",
        method="POST",
        payload={
            "user_id": test_user["id"],
            "category_id": test_category["id"],
            "account_id": account["id"],
            "amount": 300,
        },
        token=test_user["token"],
    )

    assert status == 201

    status, records = api(
        expense_url,
        f"/record?account_id={account['id']}",
        token=test_user["token"],
    )

    assert status == 200

    assert any(item["id"] == record["id"] for item in records)

    assert all(item["account_id"] == account["id"] for item in records)


def test_accounts_without_token(api, expense_url):
    status, _ = api(
        expense_url,
        "/account",
    )

    assert status == 401
