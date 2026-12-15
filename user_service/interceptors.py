from contextvars import ContextVar

import grpc
from grpc_auth import validate_access_token

authenticated_user = ContextVar(
    "authenticated_user",
    default=None,
)

authorization_token = ContextVar(
    "authorization_token",
    default=None,
)


class RBACServerInterceptor(grpc.ServerInterceptor):
    def __init__(self, app, method_roles_map):
        self.app = app
        self.method_roles_map = method_roles_map

    def intercept_service(
        self,
        continuation,
        handler_call_details,
    ):
        handler = continuation(handler_call_details)

        if handler is None:
            return None

        method = handler_call_details.method
        required_roles = self.method_roles_map.get(method)

        if handler.unary_unary is None:
            return handler

        def authorize(request, context):
            if required_roles is None:
                context.abort(
                    grpc.StatusCode.PERMISSION_DENIED,
                    "Method has no authorization policy",
                )

            metadata = dict(context.invocation_metadata())
            authorization = metadata.get("authorization", "")
            parts = authorization.split()

            if (
                len(parts) != 2
                or parts[0].lower() != "bearer"
            ):
                context.abort(
                    grpc.StatusCode.UNAUTHENTICATED,
                    "Bearer access token is required",
                )

            token = parts[1]

            with self.app.app_context():
                user = validate_access_token(token)

                if user is None:
                    context.abort(
                        grpc.StatusCode.UNAUTHENTICATED,
                        "Invalid or expired access token",
                    )

                if user.role not in required_roles:
                    context.abort(
                        grpc.StatusCode.PERMISSION_DENIED,
                        "Access denied by gRPC RBAC Interceptor",
                    )

                user_context = authenticated_user.set(user)
                token_context = authorization_token.set(token)

                try:
                    return handler.unary_unary(
                        request,
                        context,
                    )

                finally:
                    authenticated_user.reset(user_context)
                    authorization_token.reset(token_context)

        return grpc.unary_unary_rpc_method_handler(
            authorize,
            request_deserializer=handler.request_deserializer,
            response_serializer=handler.response_serializer,
        )
        