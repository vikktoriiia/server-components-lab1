import logging
import os
from concurrent import futures

import grpc
from app import create_app
from extensions import db
from interceptors import (
    RBACServerInterceptor,
    authenticated_user,
    authorization_token,
)
from models import User
from opentelemetry.instrumentation.grpc import GrpcInstrumentorServer

from proto import auth_pb2, auth_pb2_grpc

logger = logging.getLogger(__name__)


class AuthService(auth_pb2_grpc.AuthServiceServicer):
    def ValidateToken(self, request, context):
        logger.info("gRPC ValidateToken started")

        user = authenticated_user.get()
        token = authorization_token.get()

        if user is None:
            context.abort(
                grpc.StatusCode.UNAUTHENTICATED,
                "Authentication is required",
            )

        if request.token and request.token != token:
            context.abort(
                grpc.StatusCode.UNAUTHENTICATED,
                "Token does not match authorization metadata",
            )

        logger.info("gRPC ValidateToken completed")

        return auth_pb2.ValidateTokenResponse(
            is_valid=True,
            user_id=str(user.id),
            roles=[user.role],
        )

    def GetUser(self, request, context):
        logger.info("gRPC GetUser started")

        caller = authenticated_user.get()

        if caller is None:
            context.abort(
                grpc.StatusCode.UNAUTHENTICATED,
                "Authentication is required",
            )

        try:
            user_id = int(request.user_id)

        except (TypeError, ValueError):
            context.abort(
                grpc.StatusCode.INVALID_ARGUMENT,
                "Invalid user ID",
            )

        if not 1 <= user_id <= 2147483647:
            context.abort(
                grpc.StatusCode.INVALID_ARGUMENT,
                "Invalid user ID",
            )

        if caller.role == "user" and caller.id != user_id:
            context.abort(
                grpc.StatusCode.PERMISSION_DENIED,
                "Access to another user is denied",
            )

        user = db.session.get(User, user_id)

        if user is None:
            logger.info("gRPC GetUser: user not found")

            return auth_pb2.GetUserResponse(
                exists=False,
            )

        logger.info("gRPC GetUser completed")

        return auth_pb2.GetUserResponse(
            exists=True,
            user_id=str(user.id),
            roles=[user.role],
            default_currency_id=user.default_currency_id,
        )


def start_grpc_server(app):
    method_roles_map = {
        "/auth.AuthService/ValidateToken": (
            "user",
            "auditor",
            "admin",
        ),
        "/auth.AuthService/GetUser": (
            "user",
            "admin",
        ),
    }

    if os.getenv("OTEL_ENABLED", "false").lower() == "true":
        GrpcInstrumentorServer().instrument()

    server = grpc.server(
        futures.ThreadPoolExecutor(max_workers=10),
        interceptors=[
            RBACServerInterceptor(
                app,
                method_roles_map,
            ),
        ],
    )

    auth_pb2_grpc.add_AuthServiceServicer_to_server(
        AuthService(),
        server,
    )

    port = app.config["GRPC_PORT"]

    bound_port = server.add_insecure_port(f"[::]:{port}")

    if bound_port == 0:
        raise RuntimeError(f"Could not bind gRPC server to port {port}")

    server.start()

    logger.info(
        "User Service gRPC server started on port %s",
        port,
    )

    return server


def serve():
    app = create_app()
    server = start_grpc_server(app)

    try:
        server.wait_for_termination()

    except KeyboardInterrupt:
        server.stop(grace=5).wait()


if __name__ == "__main__":
    serve()
