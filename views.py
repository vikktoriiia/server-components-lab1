from datetime import datetime, timezone

from flask import Blueprint, jsonify, request
from marshmallow import ValidationError
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from extensions import db
from models import Category, Currency, Record, User
from schemas import (
    CategoryCreateSchema,
    CategorySchema,
    CurrencyCreateSchema,
    CurrencySchema,
    RecordCreateSchema,
    RecordDTOSchema,
    RecordFilterSchema,
    RecordSchema,
    UserCreateSchema,
    UserDTOSchema,
    UserSchema,
)

api = Blueprint("api", __name__)


def error_response(error, message, status=400):
    return jsonify({"error": error, "message": message}), status


def load_json(schema):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise ValidationError("JSON object is required")

    return schema.load(data)


def find_currency(code):
    return db.session.scalar(db.select(Currency).where(Currency.code == code))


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


# Healthcheck endpoints


@api.get("/healthz/live")
def liveness_check():
    return jsonify(
        {
            "status": "alive",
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
                "database": "disconnected",
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        ), 503

    return jsonify(
        {
            "status": "ready",
            "database": "connected",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    ), 200


# Currency endpoints


@api.get("/currency")
def get_currencies():
    currencies = db.session.scalars(db.select(Currency).order_by(Currency.id)).all()

    return jsonify(CurrencySchema(many=True).dump(currencies)), 200


@api.post("/currency")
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
def get_currency(currency_id):
    currency = db.session.get(Currency, currency_id)

    if currency is None:
        return error_response("not_found", "Currency not found", 404)

    return jsonify(CurrencySchema().dump(currency)), 200


# User endpoints


@api.get("/users")
def get_users():
    users = db.session.scalars(db.select(User).order_by(User.id)).all()

    return jsonify(UserSchema(many=True).dump(users)), 200


@api.get("/user/<int:user_id>")
def get_user(user_id):
    user = db.session.get(User, user_id)

    if user is None:
        return error_response("not_found", "User not found", 404)

    return jsonify(UserSchema().dump(user)), 200


@api.post("/user")
def create_user():
    data = load_json(UserCreateSchema())

    currency_id = data.get("default_currency_id")

    if currency_id is None:
        currency = find_currency("UAH")
    else:
        currency = db.session.get(Currency, currency_id)

    if currency is None:
        return error_response("not_found", "Currency not found", 404)

    dto = UserDTOSchema().load(
        {
            "name": data["name"],
            "default_currency_id": currency.id,
        }
    )

    user = User(**dto)

    db.session.add(user)
    db.session.commit()

    return jsonify(UserSchema().dump(user)), 201


@api.patch("/user/<int:user_id>/currency")
def update_user_currency(user_id):
    user = db.session.get(User, user_id)

    if user is None:
        return error_response("not_found", "User not found", 404)

    data = load_json(UserCreateSchema(only=("default_currency_id",)))

    if "default_currency_id" not in data:
        return error_response(
            "invalid_request",
            "default_currency_id is required",
        )

    currency = db.session.get(Currency, data["default_currency_id"])

    if currency is None:
        return error_response("not_found", "Currency not found", 404)

    dto = UserDTOSchema().load(
        {
            "name": user.name,
            "default_currency_id": currency.id,
        }
    )

    user.default_currency_id = dto["default_currency_id"]
    db.session.commit()

    return jsonify(UserSchema().dump(user)), 200


@api.delete("/user/<int:user_id>")
def delete_user(user_id):
    user = db.session.get(User, user_id)

    if user is None:
        return error_response("not_found", "User not found", 404)

    db.session.delete(user)
    db.session.commit()

    return "", 204


# Category endpoints


@api.get("/category")
def get_categories():
    categories = db.session.scalars(db.select(Category).order_by(Category.id)).all()

    return jsonify(CategorySchema(many=True).dump(categories)), 200


@api.post("/category")
def create_category():
    data = load_json(CategoryCreateSchema())
    category = Category(**data)

    db.session.add(category)
    db.session.commit()

    return jsonify(CategorySchema().dump(category)), 201


@api.delete("/category/<int:category_id>")
def delete_category(category_id):
    category = db.session.get(Category, category_id)

    if category is None:
        return error_response("not_found", "Category not found", 404)

    db.session.delete(category)
    db.session.commit()

    return "", 204


# Record endpoints


@api.post("/record")
def create_record():
    data = load_json(RecordCreateSchema())

    user = db.session.get(User, data["user_id"])

    if user is None:
        return error_response("not_found", "User not found", 404)

    category = db.session.get(Category, data["category_id"])

    if category is None:
        return error_response("not_found", "Category not found", 404)

    if "currency_code" in data:
        currency = find_currency(data["currency_code"])
    else:
        currency = user.default_currency

    if currency is None:
        return error_response("not_found", "Currency not found", 404)

    dto = RecordDTOSchema().load(
        {
            "user_id": user.id,
            "category_id": category.id,
            "currency_id": currency.id,
            "amount": data["amount"],
        }
    )

    record = Record(**dto)

    db.session.add(record)
    db.session.commit()

    return jsonify(RecordSchema().dump(record)), 201


@api.get("/record/<int:record_id>")
def get_record(record_id):
    record = db.session.get(Record, record_id)

    if record is None:
        return error_response("not_found", "Record not found", 404)

    return jsonify(RecordSchema().dump(record)), 200


@api.delete("/record/<int:record_id>")
def delete_record(record_id):
    record = db.session.get(Record, record_id)

    if record is None:
        return error_response("not_found", "Record not found", 404)

    db.session.delete(record)
    db.session.commit()

    return "", 204


@api.get("/record")
def filter_records():
    if "user_id" not in request.args and "category_id" not in request.args:
        return error_response(
            "invalid_request",
            (
                "At least one query parameter "
                "('user_id' or 'category_id') is required for filtration"
            ),
        )

    data = RecordFilterSchema().load(request.args.to_dict())

    query = db.select(Record)

    if "user_id" in data:
        query = query.where(Record.user_id == data["user_id"])

    if "category_id" in data:
        query = query.where(Record.category_id == data["category_id"])

    records = db.session.scalars(query.order_by(Record.id)).all()

    return jsonify(RecordSchema(many=True).dump(records)), 200
