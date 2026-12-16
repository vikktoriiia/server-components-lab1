import logging

from business_metrics import record_expense_created
from extensions import db
from models import Account, Category, Currency, Record
from opentelemetry import trace
from schemas import RecordCreateSchema, RecordDTOSchema

logger = logging.getLogger(__name__)
tracer = trace.get_tracer("expense-service.business")


class ServiceError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.message = message
        self.status = status


def get_resource(model, resource_id):
    if not 1 <= resource_id <= 2147483647:
        return None

    return db.session.get(model, resource_id)


def find_currency(code):
    return db.session.scalar(db.select(Currency).where(Currency.code == code))


def can_access_category(category, actor):
    return (
        actor.role in ("admin", "auditor")
        or category.owner_id is None
        or category.owner_id == actor.id
    )


def can_access_record(record, actor):
    return actor.role in ("admin", "auditor") or record.user_id == actor.id


def can_access_account(account, actor):
    return actor.role in ("admin", "auditor") or account.user_id == actor.id


@tracer.start_as_current_span("expense.create_record")
def create_record(data, actor, user_service_client):
    logger.info("Expense creation started")

    data = RecordCreateSchema().load(data)

    if actor.role not in ("user", "admin"):
        raise ServiceError(
            "Access denied: insufficient privileges",
            403,
        )

    if actor.role == "user" and data["user_id"] != actor.id:
        raise ServiceError("User not found", 404)

    # Synchronous gRPC request to User Service.
    user = user_service_client.get_user(data["user_id"])

    if user is None:
        raise ServiceError("User not found", 404)

    category = get_resource(
        Category,
        data["category_id"],
    )

    if category is None:
        raise ServiceError("Category not found", 404)

    if not can_access_category(category, actor):
        raise ServiceError("Category not found", 404)

    if category.owner_id is not None and category.owner_id != user.id:
        raise ServiceError("Category not found", 404)

    account = None

    if "account_id" in data:
        account = get_resource(
            Account,
            data["account_id"],
        )

        if (
            account is None
            or account.user_id != user.id
            or not can_access_account(account, actor)
        ):
            raise ServiceError("Account not found", 404)

    if "currency_code" in data:
        currency = find_currency(data["currency_code"])

    elif account is not None:
        currency = account.currency

    else:
        currency = get_resource(
            Currency,
            user.default_currency_id,
        )

    if currency is None:
        raise ServiceError("Currency not found", 404)

    if account is not None and currency.id != account.currency_id:
        raise ServiceError("Record currency must match account currency")

    dto = RecordDTOSchema().load(
        {
            "user_id": user.id,
            "category_id": category.id,
            "currency_id": currency.id,
            "account_id": (account.id if account is not None else None),
            "amount": data["amount"],
        }
    )

    record = Record(**dto)

    currency_code = currency.code
    amount = dto["amount"]

    db.session.add(record)
    db.session.commit()

    record_expense_created(
        amount,
        currency_code,
    )

    span = trace.get_current_span()

    span.set_attribute(
        "expense.currency",
        currency_code,
    )

    span.set_attribute(
        "expense.created",
        True,
    )

    logger.info("Expense record created successfully")

    return record
