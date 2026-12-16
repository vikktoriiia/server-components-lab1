import grpc
import pytest

from proto import auth_pb2, auth_pb2_grpc


@pytest.fixture
def grpc_stub(grpc_url):
    with grpc.insecure_channel(grpc_url) as channel:
        yield auth_pb2_grpc.AuthServiceStub(channel)


def test_validate_token(grpc_stub, test_user):
    response = grpc_stub.ValidateToken(
        auth_pb2.ValidateTokenRequest(
            token=test_user["token"],
        ),
        metadata=(("authorization", f"Bearer {test_user['token']}"),),
        timeout=5,
    )

    assert response.is_valid is True
    assert response.user_id == str(test_user["id"])
    assert "user" in response.roles


def test_validate_token_without_metadata(grpc_stub):
    with pytest.raises(grpc.RpcError) as exc:
        grpc_stub.ValidateToken(
            auth_pb2.ValidateTokenRequest(),
            timeout=5,
        )

    assert exc.value.code() == grpc.StatusCode.UNAUTHENTICATED


def test_validate_invalid_token(grpc_stub):
    with pytest.raises(grpc.RpcError) as exc:
        grpc_stub.ValidateToken(
            auth_pb2.ValidateTokenRequest(
                token="invalid_token",
            ),
            metadata=(("authorization", "Bearer invalid_token"),),
            timeout=5,
        )

    assert exc.value.code() == grpc.StatusCode.UNAUTHENTICATED


def test_get_user(grpc_stub, test_user):
    response = grpc_stub.GetUser(
        auth_pb2.GetUserRequest(
            user_id=str(test_user["id"]),
        ),
        metadata=(("authorization", f"Bearer {test_user['token']}"),),
        timeout=5,
    )

    assert response.exists is True
    assert response.user_id == str(test_user["id"])
    assert "user" in response.roles
    assert response.default_currency_id > 0


def test_get_user_without_metadata(grpc_stub, test_user):
    with pytest.raises(grpc.RpcError) as exc:
        grpc_stub.GetUser(
            auth_pb2.GetUserRequest(
                user_id=str(test_user["id"]),
            ),
            timeout=5,
        )

    assert exc.value.code() == grpc.StatusCode.UNAUTHENTICATED
