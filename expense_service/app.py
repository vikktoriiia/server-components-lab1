from flask import Flask
from json_rpc import rpc

from config import Config
from extensions import db, migrate
from views import api


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)

    if test_config is not None:
        app.config.update(test_config)

    db.init_app(app)
    migrate.init_app(app, db)

    app.register_blueprint(api)
    app.register_blueprint(rpc)

    return app
    