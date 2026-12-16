def test_create_record(
    api,
    expense_url,
    test_user,
    test_category,
):
    status, record = api(
        expense_url,
        "/record",
        method="POST",
        payload={
            "user_id": test_user["id"],
            "category_id": test_category["id"],
            "amount": 150.50,
        },
        token=test_user["token"],
    )

    assert status == 201
    assert record["user_id"] == test_user["id"]
    assert record["category_id"] == test_category["id"]
    assert float(record["amount"]) == 150.50
    assert record["currency_code"] == "UAH"


def test_create_record_with_invalid_amount(
    api,
    expense_url,
    test_user,
    test_category,
):
    status, _ = api(
        expense_url,
        "/record",
        method="POST",
        payload={
            "user_id": test_user["id"],
            "category_id": test_category["id"],
            "amount": -100,
        },
        token=test_user["token"],
    )

    assert status == 400


def test_create_record_without_token(
    api,
    expense_url,
    test_user,
    test_category,
):
    status, _ = api(
        expense_url,
        "/record",
        method="POST",
        payload={
            "user_id": test_user["id"],
            "category_id": test_category["id"],
            "amount": 100,
        },
    )

    assert status == 401


def test_get_own_records(
    api,
    expense_url,
    test_user,
    test_category,
):
    status, record = api(
        expense_url,
        "/record",
        method="POST",
        payload={
            "user_id": test_user["id"],
            "category_id": test_category["id"],
            "amount": 200,
        },
        token=test_user["token"],
    )

    assert status == 201

    status, records = api(
        expense_url,
        f"/record?user_id={test_user['id']}",
        token=test_user["token"],
    )

    assert status == 200
    assert any(item["id"] == record["id"] for item in records)

    assert all(item["user_id"] == test_user["id"] for item in records)


def test_get_record_by_id(
    api,
    expense_url,
    test_user,
    test_category,
):
    status, record = api(
        expense_url,
        "/record",
        method="POST",
        payload={
            "user_id": test_user["id"],
            "category_id": test_category["id"],
            "amount": 50,
        },
        token=test_user["token"],
    )

    assert status == 201

    status, result = api(
        expense_url,
        f"/record/{record['id']}",
        token=test_user["token"],
    )

    assert status == 200
    assert result["id"] == record["id"]


def test_delete_record(
    api,
    expense_url,
    test_user,
    test_category,
):
    status, record = api(
        expense_url,
        "/record",
        method="POST",
        payload={
            "user_id": test_user["id"],
            "category_id": test_category["id"],
            "amount": 25,
        },
        token=test_user["token"],
    )

    assert status == 201

    status, _ = api(
        expense_url,
        f"/record/{record['id']}",
        method="DELETE",
        token=test_user["token"],
    )

    assert status in (200, 204)

    status, _ = api(
        expense_url,
        f"/record/{record['id']}",
        token=test_user["token"],
    )

    assert status == 404
