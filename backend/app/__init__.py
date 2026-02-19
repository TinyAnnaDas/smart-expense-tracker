from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from config import config

db = SQLAlchemy()


def create_app(config_name="default"):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    db.init_app(app)
    CORS(app)

    from app.routes import expenses
    app.register_blueprint(expenses.bp)

    from app.errors import register_error_handlers
    register_error_handlers(app)

    from app.logging_config import configure_logging
    configure_logging(app)

    with app.app_context():
        db.create_all()

    return app
