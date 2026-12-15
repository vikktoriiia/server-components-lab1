import os

from sqlalchemy import URL


class Config:
    SQLALCHEMY_DATABASE_URI = URL.create(
        drivername="postgresql+psycopg",
        username=os.getenv("POSTGRES_USER", "expense_service_user"),
        password=os.getenv("POSTGRES_PASSWORD", "expense_service_password"),
        host=os.getenv("POSTGRES_HOST", "127.0.0.1"),
        port=int(os.getenv("POSTGRES_PORT", "5433")),
        database=os.getenv("POSTGRES_DB", "expense_service_db"),
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
    }

    USER_SERVICE_GRPC_HOST = os.getenv(
        "USER_SERVICE_GRPC_HOST",
        "127.0.0.1:50051",
    )

    GRPC_TIMEOUT = float(
        os.getenv("GRPC_TIMEOUT", "5")
    )

    INTERNAL_SERVICE_TOKEN = os.getenv(
        "INTERNAL_SERVICE_TOKEN",
        "",
    )
    