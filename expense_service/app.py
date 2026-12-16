import logging
import os

from app_metrics import register_http_metrics
from config import Config
from extensions import db, migrate
from flask import Flask, request
from json_rpc import rpc
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from opentelemetry.instrumentation.grpc import GrpcInstrumentorClient
from opentelemetry.instrumentation.sqlalchemy import (
    SQLAlchemyInstrumentor,
)
from telemetry import init_telemetry
from views import api

logger = logging.getLogger(__name__)


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)

    if test_config is not None:
        app.config.update(test_config)

    telemetry_enabled = os.getenv("OTEL_ENABLED", "false").lower() == "true"

    if telemetry_enabled:
        init_telemetry("expense-service")

    db.init_app(app)
    migrate.init_app(app, db)

    app.register_blueprint(api)
    app.register_blueprint(rpc)

    if telemetry_enabled:
        FlaskInstrumentor().instrument_app(
            app,
            excluded_urls="healthz/live,healthz/ready",
        )

        with app.app_context():
            SQLAlchemyInstrumentor().instrument(engine=db.engine)

        GrpcInstrumentorClient().instrument()

        register_http_metrics(
            app,
            "expense-service",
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

    return app
