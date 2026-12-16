import logging
import os

import click
from app_metrics import register_http_metrics
from auth import configure_jwt, hash_password
from config import Config
from expense_client import (
    ExpenseServiceUnavailable,
    get_currency,
)
from extensions import db, jwt, migrate
from flask import Flask, request
from marshmallow import ValidationError
from models import User
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from opentelemetry.instrumentation.sqlalchemy import (
    SQLAlchemyInstrumentor,
)
from opentelemetry.instrumentation.urllib import URLLibInstrumentor
from schemas import RegisterSchema
from sqlalchemy.exc import IntegrityError
from telemetry import init_telemetry
from views import api

logger = logging.getLogger(__name__)


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)

    if test_config is not None:
        app.config.update(test_config)

    jwt_secret = app.config.get("JWT_SECRET_KEY")

    if not jwt_secret or len(jwt_secret.encode("utf-8")) < 32:
        raise RuntimeError("JWT_SECRET_KEY must contain at least 32 bytes")

    telemetry_enabled = os.getenv("OTEL_ENABLED", "false").lower() == "true"

    if telemetry_enabled:
        init_telemetry("user-service")

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    configure_jwt()

    app.register_blueprint(api)

    if telemetry_enabled:
        FlaskInstrumentor().instrument_app(
            app,
            excluded_urls="healthz/live,healthz/ready",
        )

        with app.app_context():
            SQLAlchemyInstrumentor().instrument(engine=db.engine)

        URLLibInstrumentor().instrument()

        register_http_metrics(
            app,
            "user-service",
        )

        @app.before_request
        def log_request():
            if not request.path.startswith("/healthz/"):
                logger.info(
                    "HTTP request started: %s %s",
                    request.method,
                    request.url_rule or "unmatched",
                )

        @app.after_request
        def log_response(response):
            if not request.path.startswith("/healthz/"):
                logger.info(
                    "HTTP request completed: %s %s status=%s",
                    request.method,
                    request.url_rule or "unmatched",
                    response.status_code,
                )

            return response

    @app.cli.command("create-admin")
    @click.option("--name", prompt="Administrator name")
    @click.option("--username", prompt="Administrator username")
    @click.password_option()
    def create_admin(name, username, password):
        """Create an administrator securely from the command line."""

        try:
            data = RegisterSchema().load(
                {
                    "name": name,
                    "username": username,
                    "password": password,
                }
            )

        except ValidationError as exc:
            raise click.ClickException(str(exc.messages)) from exc

        existing_user = db.session.scalar(
            db.select(User).where(User.username == data["username"])
        )

        if existing_user is not None:
            raise click.ClickException("Username already exists.")

        try:
            currency = get_currency()

        except ExpenseServiceUnavailable as exc:
            raise click.ClickException(str(exc)) from exc

        if currency is None:
            raise click.ClickException("Default currency UAH not found.")

        admin = User(
            name=data["name"],
            username=data["username"],
            password_hash=hash_password(data["password"]),
            role="admin",
            default_currency_id=currency["id"],
        )

        db.session.add(admin)

        try:
            db.session.commit()

        except IntegrityError as exc:
            db.session.rollback()

            raise click.ClickException("Could not create administrator.") from exc

        click.echo("Administrator created successfully.")
        click.echo(f"ID: {admin.id}")
        click.echo(f"Username: {admin.username}")
        click.echo(f"Role: {admin.role}")

    return app
