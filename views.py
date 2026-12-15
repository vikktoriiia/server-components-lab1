from datetime import datetime, timezone

from flask import Blueprint, jsonify, request
from flask_jwt_extended import (
    create_access_token,
    current_user,
    jwt_required,
)
from marshmallow import ValidationError
from sqlalchemy import or_, text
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
from models import Category, Currency, Record, User
from schemas import (
    CategoryCreateSchema,
    CategorySchema,
    CurrencyCreateSchema,
    CurrencySchema,
    LoginSchema,
    RecordCreateSchema,
    RecordDTOSchema,
    RecordFilterSchema,
    RecordSchema,
    RegisterSchema,
    RoleUpdateSchema,
    UserCreateSchema,
    UserDTOSchema,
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


def find_currency(code):
    return db.session.scalar(
        db.select(Currency).where(Currency.code == code)
    )


def find_user_by_username(username):
    return db.session.scalar(
        db.select(User).where(User.username == username)
    )


def get_resource(model, resource_id):
    if not 1 <= resource_id <= 2147483647:
        return None

    return db.session.get(model, resource_id)


def can_access_user(user_id):
    return (
        current_user.role in ("admin", "auditor")
        or current_user.id == user_id
    )


def can_access_record(record):
    return (
        current_user.role in ("admin", "auditor")
        or current_user.id == record.user_id
    )


def can_access_category(category):
    return (
        current_user.role in ("admin", "auditor")
        or category.owner_id is None
        or category.owner_id == current_user.id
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

    currency_id = data.get("default_currency_id")

    if currency_id is None:
        currency = find_currency("UAH")
    else:
        currency = get_resource(Currency, currency_id)

    if currency is None:
        return not_found("Currency")

    dto = UserRegistrationDTOSchema().load(
        {
            "name": data["name"],
            "username": data["username"],
            "password_hash": hash_password(data["password"]),
            "role": "user",
            "default_currency_id": currency.id,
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


# Currency endpoints


@api.get("/currency")
@jwt_required()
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
@jwt_required()
def get_currency(currency_id):
    currency = get_resource(Currency, currency_id)

    if currency is None:
        return not_found("Currency")

    return jsonify(CurrencySchema().dump(currency)), 200


# User endpoints


@api.get("/users")
@roles_required("auditor", "admin")
def get_users():
    users = db.session.scalars(
        db.select(User).order_by(User.id)
    ).all()

    return jsonify(UserSchema(many=True).dump(users)), 200


@api.get("/user/<int:user_id>")
@jwt_required()
def get_user(user_id):
    if not can_access_user(user_id):
        return not_found("User")

    user = get_resource(User, user_id)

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

    user = get_resource(User, user_id)

    if user is None:
        return not_found("User")

    data = load_json(
        UserCreateSchema(only=("default_currency_id",))
    )

    if "default_currency_id" not in data:
        return error_response(
            "invalid_request",
            "default_currency_id is required",
        )

    currency = get_resource(
        Currency,
        data["default_currency_id"],
    )

    if currency is None:
        return not_found("Currency")

    dto = UserDTOSchema().load(
        {
            "name": user.name,
            "default_currency_id": currency.id,
        }
    )

    user.default_currency_id = dto["default_currency_id"]

    db.session.commit()

    return jsonify(UserSchema().dump(user)), 200


@api.patch("/user/<int:user_id>/role")
@roles_required("admin")
def update_user_role(user_id):
    user = get_resource(User, user_id)

    if user is None:
        return not_found("User")

    data = load_json(RoleUpdateSchema())

    if user.id == current_user.id and data["role"] != "admin":
        return forbidden("Administrator cannot remove own admin role")

    user.role = data["role"]

    db.session.commit()

    return jsonify(UserSchema().dump(user)), 200


@api.delete("/user/<int:user_id>")
@roles_required("admin")
def delete_user(user_id):
    user = get_resource(User, user_id)

    if user is None:
        return not_found("User")

    if user.id == current_user.id:
        return forbidden("Administrator cannot delete own account")

    db.session.delete(user)
    db.session.commit()

    return "", 204


# Category endpoints


@api.get("/category")
@jwt_required()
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


# Record endpoints


@api.post("/record")
@roles_required("user", "admin")
def create_record():
    data = load_json(RecordCreateSchema())

    if (
        current_user.role == "user"
        and data["user_id"] != current_user.id
    ):
        return not_found("User")

    user = get_resource(User, data["user_id"])

    if user is None:
        return not_found("User")

    category = get_resource(
        Category,
        data["category_id"],
    )

    if category is None:
        return not_found("Category")

    if not can_access_category(category):
        return not_found("Category")

    if (
        category.owner_id is not None
        and category.owner_id != user.id
    ):
        return not_found("Category")

    if "currency_code" in data:
        currency = find_currency(data["currency_code"])
    else:
        currency = user.default_currency

    if currency is None:
        return not_found("Currency")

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
@jwt_required()
def get_record(record_id):
    record = get_resource(Record, record_id)

    if record is None or not can_access_record(record):
        return not_found("Record")

    return jsonify(RecordSchema().dump(record)), 200


@api.delete("/record/<int:record_id>")
@roles_required("user", "admin")
def delete_record(record_id):
    record = get_resource(Record, record_id)

    if record is None or not can_access_record(record):
        return not_found("Record")

    db.session.delete(record)
    db.session.commit()

    return "", 204


@api.get("/record")
@jwt_required()
def filter_records():
    if (
        "user_id" not in request.args
        and "category_id" not in request.args
    ):
        return error_response(
            "invalid_request",
            (
                "At least one query parameter "
                "('user_id' or 'category_id') is required for filtration"
            ),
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

        if current_user.role == "user":
            if category is not None and not can_access_category(category):
                return not_found("Category")

        query = query.where(
            Record.category_id == data["category_id"]
        )

    records = db.session.scalars(
        query.order_by(Record.id)
    ).all()

    return jsonify(
        RecordSchema(many=True).dump(records)
    ), 200