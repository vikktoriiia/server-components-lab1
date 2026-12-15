import os
import secrets

import pytest
from flask_migrate import upgrade
from sqlalchemy import text
from sqlalchemy.engine import make_url

from app import create_app
from auth import hash_password
from extensions import db
from models import Category, Currency, Record, User

TEST_PASSWORD = "TestPassword123!"


@pytest.fixture(scope="session")
def app():
    database_url = os.getenv("TEST_DATABASE_URL")

    if not database_url:
        raise RuntimeError(
            "TEST_DATABASE_URL environment variable is required"
        )

    url = make_url(database_url)

    if (
        url.get_backend_name() != "postgresql"
        or url.database != "expense_tracker_test"
    ):
        raise RuntimeError(
            "Tests must use the isolated expense_tracker_test database"
        )

    application = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": database_url,
            "JWT_SECRET_KEY": secrets.token_hex(32),
        }
    )

    with application.app_context():
        upgrade()

    yield application

    with application.app_context():
        db.session.remove()
        db.engine.dispose()


@pytest.fixture(autouse=True)
def clean_database(app):
    def reset_database():
        db.session.remove()

        db.session.execute(
            text(
                "TRUNCATE TABLE records, categories, users, currencies "
                "RESTART IDENTITY CASCADE"
            )
        )

        currency = Currency(code="UAH", rate="1.00000000")

        db.session.add(currency)
        db.session.commit()
        db.session.remove()

    with app.app_context():
        reset_database()

    yield

    with app.app_context():
        reset_database()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def sample_data(app):
    with app.app_context():
        currency = db.session.scalar(
            db.select(Currency).where(Currency.code == "UAH")
        )

        password_hash = hash_password(TEST_PASSWORD)

        users = {
            "user": User(
                name="Regular User",
                username="regular_user",
                password_hash=password_hash,
                role="user",
                default_currency_id=currency.id,
            ),
            "other_user": User(
                name="Other User",
                username="other_user",
                password_hash=password_hash,
                role="user",
                default_currency_id=currency.id,
            ),
            "auditor": User(
                name="Test Auditor",
                username="test_auditor",
                password_hash=password_hash,
                role="auditor",
                default_currency_id=currency.id,
            ),
            "admin": User(
                name="Test Admin",
                username="test_admin",
                password_hash=password_hash,
                role="admin",
                default_currency_id=currency.id,
            ),
        }

        db.session.add_all(users.values())
        db.session.flush()

        global_category = Category(
            name="Food",
            owner_id=None,
        )

        personal_category = Category(
            name="Personal",
            owner_id=users["user"].id,
        )

        other_category = Category(
            name="Other Personal",
            owner_id=users["other_user"].id,
        )

        db.session.add_all(
            [
                global_category,
                personal_category,
                other_category,
            ]
        )
        db.session.flush()

        own_record = Record(
            user_id=users["user"].id,
            category_id=personal_category.id,
            currency_id=currency.id,
            amount="100.50",
        )

        foreign_record = Record(
            user_id=users["other_user"].id,
            category_id=other_category.id,
            currency_id=currency.id,
            amount="200.75",
        )

        db.session.add_all([own_record, foreign_record])
        db.session.commit()

        return {
            "users": {
                key: {
                    "id": user.id,
                    "username": user.username,
                    "role": user.role,
                }
                for key, user in users.items()
            },
            "password": TEST_PASSWORD,
            "currency_id": currency.id,
            "global_category_id": global_category.id,
            "personal_category_id": personal_category.id,
            "other_category_id": other_category.id,
            "own_record_id": own_record.id,
            "foreign_record_id": foreign_record.id,
        }


@pytest.fixture
def auth_headers(client, sample_data):
    def login_as(role):
        user = sample_data["users"][role]

        response = client.post(
            "/login",
            json={
                "username": user["username"],
                "password": sample_data["password"],
            },
        )

        assert response.status_code == 200

        token = response.get_json()["access_token"]

        return {"Authorization": f"Bearer {token}"}

    return login_as
