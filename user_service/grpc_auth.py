from dataclasses import dataclass

from flask_jwt_extended import decode_token
from flask_jwt_extended.exceptions import JWTExtendedException
from jwt.exceptions import PyJWTError

from extensions import db
from models import User


@dataclass(frozen=True)
class AuthenticatedUser:
    id: int
    role: str
    default_currency_id: int


def validate_access_token(token):
    if not isinstance(token, str) or not token:
        return None

    try:
        payload = decode_token(token, allow_expired=False)

        if payload.get("type") != "access":
            return None

        roles = payload.get("roles")

        if (
            not isinstance(roles, list)
            or len(roles) != 1
            or roles[0] not in ("user", "auditor", "admin")
        ):
            return None

        user_id = int(payload.get("sub"))

    except (
        PyJWTError,
        JWTExtendedException,
        TypeError,
        ValueError,
    ):
        return None

    if not 1 <= user_id <= 2147483647:
        return None

    user = db.session.get(User, user_id)

    if user is None or not user.password_hash:
        return None

    if user.role not in ("user", "auditor", "admin"):
        return None

    return AuthenticatedUser(
        id=user.id,
        role=user.role,
        default_currency_id=user.default_currency_id,
    )
    