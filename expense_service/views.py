from datetime import datetime, timezone
from hmac import compare_digest

from flask import Blueprint, current_app, g, jsonify, request
from grpc_client import (
    GrpcAuthenticationError,
    GrpcInvalidRequest,
    GrpcPermissionDenied,
    UserServiceUnavailable,
)
from marshmallow import ValidationError
from services import (
    ServiceError,
    can_access_account,
    can_access_category,
    can_access_record,
    create_record,
    find_currency,
    get_resource,
)
from sqlalchemy import or_, text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from auth import (
    authentication_required,
    current_user,
    forbidden,
    roles_required,
)
from extensions import db
from models import Account, Category, Currency, Record
from schemas import (
    AccountCreateSchema,
    AccountSchema,
    CategoryCreateSchema,
    CategorySchema,
    CurrencyCreateSchema,
    CurrencySchema,
    RecordFilterSchema,
    RecordSchema,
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


# Error handlers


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


@api.errorhandler(ServiceError)
def handle_service_error(error):
    db.session.rollback()

    error_codes = {
        400: "invalid_request",
        401: "unauthorized",
        403: "forbidden",
        404: "not_found",
        503: "service_unavailable",
    }

    return error_response(
        error_codes.get(error.status, "service_error"),
        error.message,
        error.status,
    )


@api.errorhandler(GrpcAuthenticationError)
def handle_grpc_authentication_error(error):
    return error_response(
        "unauthorized",
        str(error),
        401,
    )


@api.errorhandler(GrpcPermissionDenied)
def handle_grpc_permission_error(error):
    return error_response(
        "forbidden",
        str(error),
        403,
    )


@api.errorhandler(GrpcInvalidRequest)
def handle_grpc_invalid_request(error):
    return error_response(
        "invalid_request",
        str(error),
        400,
    )


@api.errorhandler(UserServiceUnavailable)
def handle_user_service_error(error):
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
            "service": "expense-service",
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
                "service": "expense-service",
                "database": "disconnected",
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        ), 503

    return jsonify(
        {
            "status": "ready",
            "service": "expense-service",
            "database": "connected",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    ), 200


# Internal currency endpoints


def internal_access_allowed():
    expected = current_app.config.get(
        "INTERNAL_SERVICE_TOKEN", ""
    )

    provided = request.headers.get(
        "X-Internal-Service-Token", ""
    )

    return bool(expected) and compare_digest(
        expected.encode("utf-8"),
        provided.encode("utf-8"),
    )


@api.get("/internal/currencies/default")
def get_internal_default_currency():
    if not internal_access_allowed():
        return forbidden()

    currency = find_currency("UAH")

    if currency is None:
        return not_found("Currency")

    return jsonify(CurrencySchema().dump(currency)), 200


@api.get("/internal/currencies/<int:currency_id>")
def get_internal_currency(currency_id):
    if not internal_access_allowed():
        return forbidden()

    currency = get_resource(Currency, currency_id)

    if currency is None:
        return not_found("Currency")

    return jsonify(CurrencySchema().dump(currency)), 200


# Currency endpoints


@api.get("/currency")
@authentication_required
def get_currencies():
    currencies = db.session.scalars(
        db.select(Currency).order_by(Currency.id)
    ).all()

    return jsonify(
        CurrencySchema(many=True).dump(currencies)
    ), 200


@api.post("/currency")
@roles_required("admin")
def create_currency():
    data = load_json(CurrencyCreateSchema())

    if find_currency(data["code"]) is not None:
        return error_response(
            "invalid_request",
            "Currency code already exists",
        )

    currency = Currency(**data)

    db.session.add(currency)
    db.session.commit()

    return jsonify(CurrencySchema().dump(currency)), 201


@api.get("/currency/<int:currency_id>")
@authentication_required
def get_currency(currency_id):
    currency = get_resource(Currency, currency_id)

    if currency is None:
        return not_found("Currency")

    return jsonify(CurrencySchema().dump(currency)), 200


# Category endpoints


@api.get("/category")
@authentication_required
def get_categories():
    query = db.select(Category)

    if current_user.role == "user":
        query = query.where(
            or_(
                Category.owner_id.is_(None),
                Category.owner_id == current_user.id,
            )
        )

    categories = db.session.scalars(
        query.order_by(Category.id)
    ).all()

    return jsonify(
        CategorySchema(many=True).dump(categories)
    ), 200


@api.post("/category")
@roles_required("user", "admin")
def create_category():
    data = load_json(CategoryCreateSchema())

    category = Category(
        name=data["name"],
        owner_id=current_user.id,
    )

    db.session.add(category)
    db.session.commit()

    return jsonify(CategorySchema().dump(category)), 201


@api.post("/category/global")
@roles_required("admin")
def create_global_category():
    data = load_json(CategoryCreateSchema())

    category = Category(
        name=data["name"],
        owner_id=None,
    )

    db.session.add(category)
    db.session.commit()

    return jsonify(CategorySchema().dump(category)), 201


@api.delete("/category/<int:category_id>")
@roles_required("user", "admin")
def delete_category(category_id):
    category = get_resource(Category, category_id)

    if category is None:
        return not_found("Category")

    if current_user.role == "user":
        if category.owner_id is None:
            return forbidden()

        if category.owner_id != current_user.id:
            return not_found("Category")

    db.session.delete(category)
    db.session.commit()

    return "", 204


# Account endpoints


@api.post("/account")
@roles_required("user", "admin")
def create_account():
    data = load_json(AccountCreateSchema())

    currency = get_resource(
        Currency,
        data["currency_id"],
    )

    if currency is None:
        return not_found("Currency")

    account = Account(
        name=data["name"],
        user_id=current_user.id,
        currency_id=currency.id,
    )

    db.session.add(account)
    db.session.commit()

    return jsonify(AccountSchema().dump(account)), 201


@api.get("/account")
@authentication_required
def get_accounts():
    query = db.select(Account)

    if current_user.role == "user":
        query = query.where(
            Account.user_id == current_user.id
        )

    accounts = db.session.scalars(
        query.order_by(Account.id)
    ).all()

    return jsonify(
        AccountSchema(many=True).dump(accounts)
    ), 200


@api.get("/account/<int:account_id>")
@authentication_required
def get_account(account_id):
    account = get_resource(Account, account_id)

    if account is None or not can_access_account(
        account,
        current_user,
    ):
        return not_found("Account")

    return jsonify(AccountSchema().dump(account)), 200


@api.delete("/account/<int:account_id>")
@roles_required("user", "admin")
def delete_account(account_id):
    account = get_resource(Account, account_id)

    if account is None or not can_access_account(
        account,
        current_user,
    ):
        return not_found("Account")

    db.session.delete(account)
    db.session.commit()

    return "", 204


# Record endpoints


@api.post("/record")
@roles_required("user", "admin")
def create_record_endpoint():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise ValidationError("JSON object is required")

    record = create_record(
        data,
        current_user,
        g.user_service_client,
    )

    return jsonify(RecordSchema().dump(record)), 201


@api.get("/record/<int:record_id>")
@authentication_required
def get_record(record_id):
    record = get_resource(Record, record_id)

    if record is None or not can_access_record(
        record,
        current_user,
    ):
        return not_found("Record")

    return jsonify(RecordSchema().dump(record)), 200


@api.delete("/record/<int:record_id>")
@roles_required("user", "admin")
def delete_record(record_id):
    record = get_resource(Record, record_id)

    if record is None or not can_access_record(
        record,
        current_user,
    ):
        return not_found("Record")

    db.session.delete(record)
    db.session.commit()

    return "", 204


@api.get("/record")
@authentication_required
def filter_records():
    if not any(
        key in request.args
        for key in ("user_id", "category_id", "account_id")
    ):
        return error_response(
            "invalid_request",
            "At least one filter parameter is required",
        )

    data = RecordFilterSchema().load(
        request.args.to_dict()
    )

    query = db.select(Record)

    if current_user.role == "user":
        if (
            "user_id" in data
            and data["user_id"] != current_user.id
        ):
            return not_found("User")

        query = query.where(
            Record.user_id == current_user.id
        )

    if "user_id" in data:
        query = query.where(
            Record.user_id == data["user_id"]
        )

    if "category_id" in data:
        category = get_resource(
            Category,
            data["category_id"],
        )

        if (
            category is not None
            and not can_access_category(category, current_user)
        ):
            return not_found("Category")

        query = query.where(
            Record.category_id == data["category_id"]
        )

    if "account_id" in data:
        account = get_resource(
            Account,
            data["account_id"],
        )

        if (
            account is not None
            and not can_access_account(account, current_user)
        ):
            return not_found("Account")

        query = query.where(
            Record.account_id == data["account_id"]
        )

    records = db.session.scalars(
        query.order_by(Record.id)
    ).all()

    return jsonify(
        RecordSchema(many=True).dump(records)
    ), 200
    