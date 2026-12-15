import pytest


@pytest.mark.parametrize(
    "role,status",
    [
        ("user", 403),
        ("auditor", 200),
        ("admin", 200),
    ],
)
def test_list_users(client, auth_headers, role, status):
    response = client.get(
        "/users",
        headers=auth_headers(role),
    )

    assert response.status_code == status


@pytest.mark.parametrize(
    "role,status",
    [
        ("user", 404),
        ("auditor", 200),
        ("admin", 200),
    ],
)
def test_read_foreign_user(
    client,
    sample_data,
    auth_headers,
    role,
    status,
):
    user_id = sample_data["users"]["other_user"]["id"]

    response = client.get(
        f"/user/{user_id}",
        headers=auth_headers(role),
    )

    assert response.status_code == status


def test_user_can_read_own_profile(
    client,
    sample_data,
    auth_headers,
):
    user_id = sample_data["users"]["user"]["id"]

    response = client.get(
        f"/user/{user_id}",
        headers=auth_headers("user"),
    )

    assert response.status_code == 200
    assert response.get_json()["id"] == user_id


@pytest.mark.parametrize(
    "role,status",
    [
        ("user", 403),
        ("auditor", 403),
        ("admin", 204),
    ],
)
def test_delete_user(
    client,
    sample_data,
    auth_headers,
    role,
    status,
):
    user_id = sample_data["users"]["other_user"]["id"]

    response = client.delete(
        f"/user/{user_id}",
        headers=auth_headers(role),
    )

    assert response.status_code == status


@pytest.mark.parametrize(
    "role,status",
    [
        ("user", 403),
        ("auditor", 403),
        ("admin", 200),
    ],
)
def test_change_user_role(
    client,
    sample_data,
    auth_headers,
    role,
    status,
):
    user_id = sample_data["users"]["other_user"]["id"]

    response = client.patch(
        f"/user/{user_id}/role",
        headers=auth_headers(role),
        json={"role": "auditor"},
    )

    assert response.status_code == status


def test_user_cannot_create_global_category(
    client,
    auth_headers,
):
    response = client.post(
        "/category/global",
        headers=auth_headers("user"),
        json={"name": "Global Category"},
    )

    assert response.status_code == 403


@pytest.mark.parametrize(
    "role,status",
    [
        ("auditor", 403),
        ("admin", 201),
    ],
)
def test_create_global_category(
    client,
    auth_headers,
    role,
    status,
):
    response = client.post(
        "/category/global",
        headers=auth_headers(role),
        json={"name": "Global Category"},
    )

    assert response.status_code == status

    if status == 201:
        assert response.get_json()["is_global"] is True
        assert response.get_json()["owner_id"] is None


@pytest.mark.parametrize(
    "role,status",
    [
        ("user", 201),
        ("auditor", 403),
        ("admin", 201),
    ],
)
def test_create_personal_category(
    client,
    sample_data,
    auth_headers,
    role,
    status,
):
    response = client.post(
        "/category",
        headers=auth_headers(role),
        json={"name": "Personal Category"},
    )

    assert response.status_code == status

    if status == 201:
        data = response.get_json()

        assert data["is_global"] is False
        assert data["owner_id"] == sample_data["users"][role]["id"]


@pytest.mark.parametrize(
    "role,status",
    [
        ("user", 403),
        ("auditor", 403),
        ("admin", 204),
    ],
)
def test_delete_global_category(
    client,
    sample_data,
    auth_headers,
    role,
    status,
):
    category_id = sample_data["global_category_id"]

    response = client.delete(
        f"/category/{category_id}",
        headers=auth_headers(role),
    )

    assert response.status_code == status


def test_user_sees_only_allowed_categories(
    client,
    sample_data,
    auth_headers,
):
    response = client.get(
        "/category",
        headers=auth_headers("user"),
    )

    assert response.status_code == 200

    category_ids = {
        item["id"] for item in response.get_json()
    }

    assert sample_data["global_category_id"] in category_ids
    assert sample_data["personal_category_id"] in category_ids
    assert sample_data["other_category_id"] not in category_ids


@pytest.mark.parametrize("role", ["admin", "auditor"])
def test_privileged_roles_see_all_categories(
    client,
    sample_data,
    auth_headers,
    role,
):
    response = client.get(
        "/category",
        headers=auth_headers(role),
    )

    assert response.status_code == 200

    category_ids = {
        item["id"] for item in response.get_json()
    }

    assert sample_data["other_category_id"] in category_ids


def test_user_cannot_delete_foreign_category(
    client,
    sample_data,
    auth_headers,
):
    category_id = sample_data["other_category_id"]

    response = client.delete(
        f"/category/{category_id}",
        headers=auth_headers("user"),
    )

    assert response.status_code == 404


def test_user_can_delete_own_category(
    client,
    sample_data,
    auth_headers,
):
    category_id = sample_data["personal_category_id"]

    response = client.delete(
        f"/category/{category_id}",
        headers=auth_headers("user"),
    )

    assert response.status_code == 204


def test_role_change_affects_existing_token(
    client,
    sample_data,
    auth_headers,
):
    auditor_headers = auth_headers("auditor")
    admin_headers = auth_headers("admin")
    auditor_id = sample_data["users"]["auditor"]["id"]

    before = client.get(
        "/users",
        headers=auditor_headers,
    )

    assert before.status_code == 200

    changed = client.patch(
        f"/user/{auditor_id}/role",
        headers=admin_headers,
        json={"role": "user"},
    )

    assert changed.status_code == 200

    after = client.get(
        "/users",
        headers=auditor_headers,
    )

    assert after.status_code == 403


def test_deleted_user_token_is_rejected(
    client,
    sample_data,
    auth_headers,
):
    user_headers = auth_headers("user")
    admin_headers = auth_headers("admin")
    user_id = sample_data["users"]["user"]["id"]

    deleted = client.delete(
        f"/user/{user_id}",
        headers=admin_headers,
    )

    assert deleted.status_code == 204

    response = client.get(
        "/category",
        headers=user_headers,
    )

    assert response.status_code == 401
    