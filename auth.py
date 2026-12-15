from functools import wraps

from argon2 import PasswordHasher
from argon2.exceptions import (
    InvalidHashError,
    VerificationError,
    VerifyMismatchError,
)
from flask import jsonify
from flask_jwt_extended import current_user, jwt_required

from extensions import db, jwt
from models import User

password_hasher = PasswordHasher(
    time_cost=3,
    memory_cost=65536,
    parallelism=4,
    hash_len=32,
    salt_len=16,
)


def hash_password(password: str) -> str:
    """Generate an Argon2id password hash."""
    return password_hasher.hash(password)


def verify_password(password: str, hashed: str | None) -> bool:
    """Verify a password against its stored hash."""
    if not hashed:
        return False

    try:
        return password_hasher.verify(hashed, password)
    except (
        VerifyMismatchError,
        VerificationError,
        InvalidHashError,
    ):
        return False


def password_needs_rehash(hashed: str) -> bool:
    """Check whether password hashing parameters need updating."""
    return password_hasher.check_needs_rehash(hashed)


def unauthorized(message):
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


def roles_required(*required_roles):
    """Require authentication and an allowed current user role."""

    def decorator(fn):
        @wraps(fn)
        @jwt_required()
        def wrapper(*args, **kwargs):
            if current_user.role not in required_roles:
                return forbidden()

            return fn(*args, **kwargs)

        return wrapper

    return decorator


def configure_jwt():
    @jwt.unauthorized_loader
    def missing_token_callback(reason):
        return unauthorized("Access token is required")

    @jwt.invalid_token_loader
    def invalid_token_callback(reason):
        return unauthorized("Invalid access token")

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return unauthorized("Access token has expired")

    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_payload):
        return unauthorized("Access token has been revoked")

    @jwt.user_lookup_loader
    def user_lookup_callback(jwt_header, jwt_data):
        identity = jwt_data.get("sub")

        try:
            user_id = int(identity)
        except (TypeError, ValueError):
            return None

        if not 1 <= user_id <= 2147483647:
            return None

        user = db.session.get(User, user_id)

        if user is None or not user.password_hash:
            return None

        return user

    @jwt.user_lookup_error_loader
    def user_lookup_error_callback(jwt_header, jwt_data):
        return unauthorized("User account is unavailable")

    @jwt.token_verification_loader
    def verify_claims_callback(jwt_header, jwt_data):
        roles = jwt_data.get("roles")

        return (
            isinstance(roles, list)
            and len(roles) == 1
            and roles[0] in ("user", "auditor", "admin")
        )

    @jwt.token_verification_failed_loader
    def verification_failed_callback(jwt_header, jwt_data):
        return unauthorized("Invalid token claims")