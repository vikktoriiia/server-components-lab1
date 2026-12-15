import pytest


@pytest.mark.parametrize(
    "role,status",
    [
        ("user", 201),
        ("auditor", 403),
        ("admin", 201),
    ],
)
def test_create_record(
    client,
    sample_data,
    auth_headers,
    role,
    status,
):
    response = client.post(
        "/record",
        headers=auth_headers(role),
        json={
            "user_id": sample_data["users"]["user"]["id"],
            "category_id": sample_data["global_category_id"],
            "amount": "150.50",
        },
    )

    assert response.status_code == status

    if status == 201:
        assert response.get_json()["amount"] == "150.50"
        assert response.get_json()["currency_code"] == "UAH"


def test_user_cannot_create_foreign_record(
    client,
    sample_data,
    auth_headers,
):
    response = client.post(
        "/record",
        headers=auth_headers("user"),
        json={
            "user_id": sample_data["users"]["other_user"]["id"],
            "category_id": sample_data["global_category_id"],
            "amount": "100.00",
        },
    )

    assert response.status_code == 404


def test_user_cannot_use_foreign_category(
    client,
    sample_data,
    auth_headers,
):
    response = client.post(
        "/record",
        headers=auth_headers("user"),
        json={
            "user_id": sample_data["users"]["user"]["id"],
            "category_id": sample_data["other_category_id"],
            "amount": "100.00",
        },
    )

    assert response.status_code == 404


@pytest.mark.parametrize(
    "role,status",
    [
        ("user", 404),
        ("auditor", 200),
        ("admin", 200),
    ],
)
def test_read_foreign_record(
    client,
    sample_data,
    auth_headers,
    role,
    status,
):
    record_id = sample_data["foreign_record_id"]

    response = client.get(
        f"/record/{record_id}",
        headers=auth_headers(role),
    )

    assert response.status_code == status


def test_user_can_read_own_record(
    client,
    sample_data,
    auth_headers,
):
    record_id = sample_data["own_record_id"]

    response = client.get(
        f"/record/{record_id}",
        headers=auth_headers("user"),
    )

    assert response.status_code == 200
    assert response.get_json()["amount"] == "100.50"


@pytest.mark.parametrize(
    "role,status",
    [
        ("user", 404),
        ("auditor", 403),
        ("admin", 204),
    ],
)
def test_delete_foreign_record(
    client,
    sample_data,
    auth_headers,
    role,
    status,
):
    record_id = sample_data["foreign_record_id"]

    response = client.delete(
        f"/record/{record_id}",
        headers=auth_headers(role),
    )

    assert response.status_code == status


def test_user_can_delete_own_record(
    client,
    sample_data,
    auth_headers,
):
    record_id = sample_data["own_record_id"]
    headers = auth_headers("user")

    response = client.delete(
        f"/record/{record_id}",
        headers=headers,
    )

    assert response.status_code == 204

    deleted = client.get(
        f"/record/{record_id}",
        headers=headers,
    )

    assert deleted.status_code == 404


@pytest.mark.parametrize(
    "role,status",
    [
        ("user", 404),
        ("auditor", 200),
        ("admin", 200),
    ],
)
def test_filter_foreign_records(
    client,
    sample_data,
    auth_headers,
    role,
    status,
):
    user_id = sample_data["users"]["other_user"]["id"]

    response = client.get(
        f"/record?user_id={user_id}",
        headers=auth_headers(role),
    )

    assert response.status_code == status


def test_filter_own_records(
    client,
    sample_data,
    auth_headers,
):
    user_id = sample_data["users"]["user"]["id"]

    response = client.get(
        f"/record?user_id={user_id}",
        headers=auth_headers("user"),
    )

    assert response.status_code == 200

    records = response.get_json()

    assert len(records) == 1
    assert records[0]["user_id"] == user_id


def test_filter_by_category_preserves_ownership(
    client,
    sample_data,
    auth_headers,
):
    category_id = sample_data["personal_category_id"]
    user_id = sample_data["users"]["user"]["id"]

    response = client.get(
        f"/record?category_id={category_id}",
        headers=auth_headers("user"),
    )

    assert response.status_code == 200

    records = response.get_json()

    assert len(records) == 1
    assert all(item["user_id"] == user_id for item in records)


def test_filter_without_parameters(
    client,
    auth_headers,
):
    response = client.get(
        "/record",
        headers=auth_headers("user"),
    )

    assert response.status_code == 400


@pytest.mark.parametrize(
    "amount",
    ["0", "-10", "NaN", "Infinity", "10.123"],
)
def test_invalid_record_amount(
    client,
    sample_data,
    auth_headers,
    amount,
):
    response = client.post(
        "/record",
        headers=auth_headers("user"),
        json={
            "user_id": sample_data["users"]["user"]["id"],
            "category_id": sample_data["global_category_id"],
            "amount": amount,
        },
    )

    assert response.status_code == 400
    