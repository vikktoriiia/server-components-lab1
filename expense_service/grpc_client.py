from dataclasses import dataclass

import grpc
from flask import current_app
from interceptors import AuthClientInterceptor

from proto import auth_pb2, auth_pb2_grpc


@dataclass(frozen=True)
class AuthenticatedUser:
    id: int
    role: str


@dataclass(frozen=True)
class RemoteUser:
    id: int
    role: str
    default_currency_id: int


class GrpcAuthenticationError(Exception):
    pass


class GrpcPermissionDenied(Exception):
    pass


class UserServiceUnavailable(Exception):
    pass


class GrpcInvalidRequest(Exception):
    pass


def handle_grpc_error(error):
    status = error.code()

    if status == grpc.StatusCode.UNAUTHENTICATED:
        raise GrpcAuthenticationError(
            error.details() or "Authentication failed"
        ) from error

    if status == grpc.StatusCode.PERMISSION_DENIED:
        raise GrpcPermissionDenied(
            error.details() or "Access denied"
        ) from error

    if status == grpc.StatusCode.INVALID_ARGUMENT:
        raise GrpcInvalidRequest(
            error.details() or "Invalid request"
        ) from error

    raise UserServiceUnavailable(
        "User Service is unavailable"
    ) from error


class UserServiceClient:
    def __init__(self, token):
        self.token = token
        self.target = current_app.config["USER_SERVICE_GRPC_HOST"]
        self.timeout = current_app.config["GRPC_TIMEOUT"]

    def validate_token(self):
        try:
            with grpc.insecure_channel(self.target) as channel:
                intercepted_channel = grpc.intercept_channel(
                    channel,
                    AuthClientInterceptor(self.token),
                )

                stub = auth_pb2_grpc.AuthServiceStub(
                    intercepted_channel
                )

                response = stub.ValidateToken(
                    auth_pb2.ValidateTokenRequest(
                        token=self.token,
                    ),
                    timeout=self.timeout,
                )

        except grpc.RpcError as error:
            handle_grpc_error(error)

        if not response.is_valid or len(response.roles) != 1:
            raise GrpcAuthenticationError(
                "Invalid access token"
            )

        return AuthenticatedUser(
            id=int(response.user_id),
            role=response.roles[0],
        )

    def get_user(self, user_id):
        try:
            with grpc.insecure_channel(self.target) as channel:
                intercepted_channel = grpc.intercept_channel(
                    channel,
                    AuthClientInterceptor(self.token),
                )

                stub = auth_pb2_grpc.AuthServiceStub(
                    intercepted_channel
                )

                response = stub.GetUser(
                    auth_pb2.GetUserRequest(
                        user_id=str(user_id),
                    ),
                    timeout=self.timeout,
                )

        except grpc.RpcError as error:
            handle_grpc_error(error)

        if not response.exists:
            return None

        if len(response.roles) != 1:
            raise UserServiceUnavailable(
                "Invalid response from User Service"
            )

        return RemoteUser(
            id=int(response.user_id),
            role=response.roles[0],
            default_currency_id=response.default_currency_id,
        )
        