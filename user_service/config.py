import os
from datetime import timedelta

from sqlalchemy import URL


class Config:
    SQLALCHEMY_DATABASE_URI = URL.create(
        drivername="postgresql+psycopg",
        username=os.getenv("POSTGRES_USER", "user_service_user"),
        password=os.getenv("POSTGRES_PASSWORD", "user_service_password"),
        host=os.getenv("POSTGRES_HOST", "127.0.0.1"),
        port=int(os.getenv("POSTGRES_PORT", "5434")),
        database=os.getenv("POSTGRES_DB", "user_service_db"),
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
    }

    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
    JWT_ALGORITHM = "HS256"
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=60)
    JWT_TOKEN_LOCATION = ["headers"]
    JWT_HEADER_NAME = "Authorization"
    JWT_HEADER_TYPE = "Bearer"

    GRPC_PORT = int(os.getenv("GRPC_PORT", "50051"))

    EXPENSE_SERVICE_URL = os.getenv(
        "EXPENSE_SERVICE_URL",
        "http://127.0.0.1:8000",
    )

    INTERNAL_SERVICE_TOKEN = os.getenv(
        "INTERNAL_SERVICE_TOKEN",
        "",
    )
    