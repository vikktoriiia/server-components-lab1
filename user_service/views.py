from datetime import datetime, timezone

from expense_client import (
    ExpenseServiceUnavailable,
    get_currency,
)
from flask import Blueprint, jsonify, request
from flask_jwt_extended import (
    create_access_token,
    current_user,
    jwt_required,
)
from marshmallow import ValidationError
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from auth import (
    forbidden,
    hash_password,
    password_needs_rehash,
    roles_required,
    unauthorized,
    verify_password,
)
from extensions import db
from models import User
from schemas import (
    LoginSchema,
    RegisterSchema,
    RoleUpdateSchema,
    UserCurrencyUpdateSchema,
    UserRegistrationDTOSchema,
    UserSchema,
)

api = Blueprint("api", __name__)


def error_response(error, message, status=400):
    return jsonify(
        {
            "error": error,
            "message": message,
        }
    ), status


def not_found(resource):
    return error_response(
        "not_found",
        f"{resource} not found",
        404,
    )


def load_json(schema):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise ValidationError("JSON object is required")

    return schema.load(data)


def find_user_by_username(username):
    return db.session.scalar(
        db.select(User).where(User.username == username)
    )


def get_user_by_id(user_id):
    if not 1 <= user_id <= 2147483647:
        return None

    return db.session.get(User, user_id)


def can_access_user(user_id):
    return (
        current_user.role in ("admin", "auditor")
        or current_user.id == user_id
    )


@api.errorhandler(ValidationError)
def handle_validation_error(error):
    return jsonify(
        {
            "error": "invalid_request",
            "message": "Validation failed",
            "details": error.messages,
        }
    ), 400


@api.errorhandler(IntegrityError)
def handle_integrity_error(error):
    db.session.rollback()

    return error_response(
        "integrity_error",
        "Database constraint violation",
    )


@api.errorhandler(ExpenseServiceUnavailable)
def handle_expense_service_error(error):
    db.session.rollback()

    return error_response(
        "service_unavailable",
        str(error),
        503,
    )


# Healthcheck endpoints


@api.get("/healthz/live")
def liveness_check():
    return jsonify(
        {
            "status": "alive",
            "service": "user-service",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    ), 200


@api.get("/healthz/ready")
def readiness_check():
    try:
        db.session.execute(text("SELECT 1"))

    except SQLAlchemyError:
        db.session.rollback()

        return jsonify(
            {
                "status": "not_ready",
                "service": "user-service",
                "database": "disconnected",
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        ), 503

    return jsonify(
        {
            "status": "ready",
            "service": "user-service",
            "database": "connected",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    ), 200


# Authentication endpoints


@api.post("/register")
def register():
    data = load_json(RegisterSchema())

    if find_user_by_username(data["username"]) is not None:
        return error_response(
            "conflict",
            "Username already exists",
            409,
        )

    currency = get_currency(
        data.get("default_currency_id")
    )

    if currency is None:
        return not_found("Currency")

    dto = UserRegistrationDTOSchema().load(
        {
            "name": data["name"],
            "username": data["username"],
            "password_hash": hash_password(data["password"]),
            "role": "user",
            "default_currency_id": currency["id"],
        }
    )

    user = User(**dto)

    db.session.add(user)

    try:
        db.session.commit()

    except IntegrityError:
        db.session.rollback()

        if find_user_by_username(data["username"]) is not None:
            return error_response(
                "conflict",
                "Username already exists",
                409,
            )

        raise

    return jsonify(UserSchema().dump(user)), 201


@api.post("/login")
def login():
    data = load_json(LoginSchema())

    user = find_user_by_username(data["username"])

    if user is None or not verify_password(
        data["password"],
        user.password_hash,
    ):
        return unauthorized("Invalid username or password")

    if password_needs_rehash(user.password_hash):
        user.password_hash = hash_password(data["password"])
        db.session.commit()

    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={
            "roles": [user.role],
        },
    )

    return jsonify(
        {
            "access_token": access_token,
            "token_type": "Bearer",
            "user": UserSchema().dump(user),
        }
    ), 200


# User endpoints


@api.get("/users")
@roles_required("auditor", "admin")
def get_users():
    users = db.session.scalars(
        db.select(User).order_by(User.id)
    ).all()

    return jsonify(
        UserSchema(many=True).dump(users)
    ), 200


@api.get("/user/<int:user_id>")
@jwt_required()
def get_user(user_id):
    if not can_access_user(user_id):
        return not_found("User")

    user = get_user_by_id(user_id)

    if user is None:
        return not_found("User")

    return jsonify(UserSchema().dump(user)), 200


@api.post("/user")
@roles_required("admin")
def create_user():
    return register()


@api.patch("/user/<int:user_id>/currency")
@roles_required("user", "admin")
def update_user_currency(user_id):
    if not can_access_user(user_id):
        return not_found("User")

    user = get_user_by_id(user_id)

    if user is None:
        return not_found("User")

    data = load_json(UserCurrencyUpdateSchema())

    currency = get_currency(data["default_currency_id"])

    if currency is None:
        return not_found("Currency")

    user.default_currency_id = currency["id"]

    db.session.commit()

    return jsonify(UserSchema().dump(user)), 200


@api.patch("/user/<int:user_id>/role")
@roles_required("admin")
def update_user_role(user_id):
    user = get_user_by_id(user_id)

    if user is None:
        return not_found("User")

    data = load_json(RoleUpdateSchema())

    if user.id == current_user.id and data["role"] != "admin":
        return forbidden(
            "Administrator cannot remove own admin role"
        )

    user.role = data["role"]

    db.session.commit()

    return jsonify(UserSchema().dump(user)), 200


@api.delete("/user/<int:user_id>")
@roles_required("admin")
def delete_user(user_id):
    user = get_user_by_id(user_id)

    if user is None:
        return not_found("User")

    if user.id == current_user.id:
        return forbidden(
            "Administrator cannot delete own account"
        )

    db.session.delete(user)
    db.session.commit()

    return "", 204