from functools import wraps

from flask import g, jsonify, request
from grpc_client import (
    GrpcAuthenticationError,
    GrpcPermissionDenied,
    UserServiceClient,
    UserServiceUnavailable,
)
from werkzeug.local import LocalProxy

current_user = LocalProxy(
    lambda: g.authenticated_user
)


def unauthorized(message="Access token is required"):
    return jsonify(
        {
            "error": "unauthorized",
            "message": message,
        }
    ), 401


def forbidden(message="Access denied: insufficient privileges"):
    return jsonify(
        {
            "error": "forbidden",
            "message": message,
        }
    ), 403


def get_access_token():
    authorization = request.headers.get(
        "Authorization",
        "",
    )

    parts = authorization.split()

    if len(parts) != 2 or parts[0].lower() != "bearer":
        return None

    return parts[1]


def authenticate_request():
    token = get_access_token()

    if token is None:
        raise GrpcAuthenticationError(
            "Bearer access token is required"
        )

    client = UserServiceClient(token)

    user = client.validate_token()

    g.authenticated_user = user
    g.user_service_client = client

    return user


def roles_required(*required_roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            try:
                user = authenticate_request()

            except GrpcAuthenticationError as error:
                return unauthorized(str(error))

            except GrpcPermissionDenied as error:
                return forbidden(str(error))

            except UserServiceUnavailable as error:
                return jsonify(
                    {
                        "error": "service_unavailable",
                        "message": str(error),
                    }
                ), 503

            if required_roles and user.role not in required_roles:
                return forbidden()

            return fn(*args, **kwargs)

        return wrapper

    return decorator


def authentication_required(fn):
    return roles_required()(fn)
    