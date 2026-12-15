import pytest


@pytest.mark.parametrize("role", ["user", "auditor", "admin"])
def test_read_currencies(
    client,
    auth_headers,
    role,
):
    response = client.get(
        "/currency",
        headers=auth_headers(role),
    )

    assert response.status_code == 200
    assert response.get_json()[0]["code"] == "UAH"


@pytest.mark.parametrize(
    "role,status",
    [
        ("user", 403),
        ("auditor", 403),
        ("admin", 201),
    ],
)
def test_create_currency(
    client,
    auth_headers,
    role,
    status,
):
    response = client.post(
        "/currency",
        headers=auth_headers(role),
        json={
            "code": "USD",
            "rate": "42.50",
        },
    )

    assert response.status_code == status


def test_user_can_change_own_currency(
    client,
    sample_data,
    auth_headers,
):
    created = client.post(
        "/currency",
        headers=auth_headers("admin"),
        json={
            "code": "EUR",
            "rate": "45.80",
        },
    )

    assert created.status_code == 201

    currency_id = created.get_json()["id"]
    user_id = sample_data["users"]["user"]["id"]

    response = client.patch(
        f"/user/{user_id}/currency",
        headers=auth_headers("user"),
        json={"default_currency_id": currency_id},
    )

    assert response.status_code == 200
    assert response.get_json()["default_currency_id"] == currency_id


@pytest.mark.parametrize(
    "role,status",
    [
        ("user", 404),
        ("auditor", 403),
        ("admin", 200),
    ],
)
def test_change_foreign_user_currency(
    client,
    sample_data,
    auth_headers,
    role,
    status,
):
    user_id = sample_data["users"]["other_user"]["id"]

    response = client.patch(
        f"/user/{user_id}/currency",
        headers=auth_headers(role),
        json={
            "default_currency_id": sample_data["currency_id"],
        },
    )

    assert response.status_code == status
