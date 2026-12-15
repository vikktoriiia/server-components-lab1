from flask import Flask

import models  # noqa: F401
from config import Config
from extensions import db, jwt, migrate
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

    app.register_blueprint(api)

    return app
