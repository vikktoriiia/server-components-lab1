import click
from expense_client import (
    ExpenseServiceUnavailable,
    get_currency,
)
from flask import Flask
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError

from auth import configure_jwt, hash_password
from config import Config
from extensions import db, jwt, migrate
from models import User
from schemas import RegisterSchema
from views import api


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)

    if test_config is not None:
        app.config.update(test_config)

    jwt_secret = app.config.get("JWT_SECRET_KEY")

    if not jwt_secret or len(jwt_secret.encode("utf-8")) < 32:
        raise RuntimeError(
            "JWT_SECRET_KEY must contain at least 32 bytes"
        )

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    configure_jwt()

    app.register_blueprint(api)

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
            raise click.ClickException(
                str(exc.messages)
            ) from exc

        existing_user = db.session.scalar(
            db.select(User).where(
                User.username == data["username"]
            )
        )

        if existing_user is not None:
            raise click.ClickException(
                "Username already exists."
            )

        try:
            currency = get_currency()

        except ExpenseServiceUnavailable as exc:
            raise click.ClickException(str(exc)) from exc

        if currency is None:
            raise click.ClickException(
                "Default currency UAH not found."
            )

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

            raise click.ClickException(
                "Could not create administrator."
            ) from exc

        click.echo("Administrator created successfully.")
        click.echo(f"ID: {admin.id}")
        click.echo(f"Username: {admin.username}")
        click.echo(f"Role: {admin.role}")

    return app