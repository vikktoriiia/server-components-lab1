import os
import secrets

import grpc
import pytest

from proto import auth_pb2, auth_pb2_grpc


@pytest.fixture(scope="session")
def admin_user(api, user_url):
    username = os.getenv("TEST_ADMIN_USERNAME", "admin")
    password = os.getenv("TEST_ADMIN_PASSWORD")

    assert password, "TEST_ADMIN_PASSWORD is required"

    status, login = api(
        user_url,
        "/login",
        method="POST",
        payload={
            "username": username,
            "password": password,
        },
    )

    assert status == 200
    assert login["user"]["role"] == "admin"

    return {
        "id": login["user"]["id"],
        "token": login["access_token"],
    }


@pytest.fixture(scope="session")
def auditor_user(api, user_url, admin_user):
    username = f"auditor_{secrets.token_hex(6)}"
    password = secrets.token_hex(16)

    status, user = api(
        user_url,
        "/register",
        method="POST",
        payload={
            "name": "Integration Test Auditor",
            "username": username,
            "password": password,
        },
    )

    assert status == 201

    user_id = user["id"]

    status, user = api(
        user_url,
        f"/user/{user_id}/role",
        method="PATCH",
        payload={"role": "auditor"},
        token=admin_user["token"],
    )

    assert status == 200
    assert user["role"] == "auditor"

    status, login = api(
        user_url,
        "/login",
        method="POST",
        payload={
            "username": username,
            "password": password,
        },
    )

    assert status == 200
    assert login["user"]["role"] == "auditor"

    yield {
        "id": user_id,
        "token": login["access_token"],
    }

    status, _ = api(
        user_url,
        f"/user/{user_id}",
        method="DELETE",
        token=admin_user["token"],
    )

    assert status in (200, 204)


def test_admin_can_list_users(api, user_url, admin_user):
    status, users = api(
        user_url,
        "/users",
        token=admin_user["token"],
    )

    assert status == 200
    assert isinstance(users, list)


def test_auditor_can_list_users(api, user_url, auditor_user):
    status, users = api(
        user_url,
        "/users",
        token=auditor_user["token"],
    )

    assert status == 200
    assert isinstance(users, list)


def test_auditor_can_read_foreign_records(
    api,
    expense_url,
    test_user,
    test_category,
    auditor_user,
):
    status, record = api(
        expense_url,
        "/record",
        method="POST",
        payload={
            "user_id": test_user["id"],
            "category_id": test_category["id"],
            "amount": 100,
        },
        token=test_user["token"],
    )

    assert status == 201

    status, result = api(
        expense_url,
        f"/record/{record['id']}",
        token=auditor_user["token"],
    )

    assert status == 200
    assert result["id"] == record["id"]


def test_auditor_cannot_create_record(
    api,
    expense_url,
    auditor_user,
    test_category,
):
    status, _ = api(
        expense_url,
        "/record",
        method="POST",
        payload={
            "user_id": auditor_user["id"],
            "category_id": test_category["id"],
            "amount": 100,
        },
        token=auditor_user["token"],
    )

    assert status == 403


def test_auditor_cannot_create_record_via_rpc(
    api,
    expense_url,
    auditor_user,
    test_category,
):
    status, response = api(
        expense_url,
        "/rpc",
        method="POST",
        payload={
            "jsonrpc": "2.0",
            "method": "create_record",
            "params": {
                "user_id": auditor_user["id"],
                "category_id": test_category["id"],
                "amount": 100,
            },
            "id": 1,
        },
        token=auditor_user["token"],
    )

    assert status == 200
    assert response["error"]["code"] == -32003


def test_regular_user_cannot_create_foreign_record(
    api,
    expense_url,
    test_user,
    test_category,
    admin_user,
):
    status, _ = api(
        expense_url,
        "/record",
        method="POST",
        payload={
            "user_id": admin_user["id"],
            "category_id": test_category["id"],
            "amount": 100,
        },
        token=test_user["token"],
    )

    assert status in (403, 404)


def test_grpc_admin_can_get_user(
    grpc_url,
    admin_user,
    test_user,
):
    with grpc.insecure_channel(grpc_url) as channel:
        stub = auth_pb2_grpc.AuthServiceStub(channel)

        response = stub.GetUser(
            auth_pb2.GetUserRequest(
                user_id=str(test_user["id"]),
            ),
            metadata=(("authorization", f"Bearer {admin_user['token']}"),),
            timeout=5,
        )

    assert response.exists is True
    assert response.user_id == str(test_user["id"])


def test_grpc_auditor_permission_denied(
    grpc_url,
    auditor_user,
    test_user,
):
    with grpc.insecure_channel(grpc_url) as channel:
        stub = auth_pb2_grpc.AuthServiceStub(channel)

        with pytest.raises(grpc.RpcError) as exc:
            stub.GetUser(
                auth_pb2.GetUserRequest(
                    user_id=str(test_user["id"]),
                ),
                metadata=(
                    (
                        "authorization",
                        f"Bearer {auditor_user['token']}",
                    ),
                ),
                timeout=5,
            )

    assert exc.value.code() == grpc.StatusCode.PERMISSION_DENIED
    assert "RBAC Interceptor" in exc.value.details()
