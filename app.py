from flask import Flask

import models  # noqa: F401
from config import Config
from extensions import db, migrate
from views import api


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)

    app.register_blueprint(api)

    return app
