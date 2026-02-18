"""Flask application factory.

Using the factory pattern lets us create multiple app instances
(e.g., one for production, one for testing) with different configs.
"""

import logging
import os

from flask import Flask
from flask_cors import CORS
from flask_migrate import Migrate

from app.config import config_by_name
from app.models import db
from app.middleware.error_handler import register_error_handlers
from app.middleware.request_id import register_request_id
from app.routes import register_routes


def create_app(config_name: str | None = None) -> Flask:
    """Create and configure the Flask application."""
    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "development")

    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )

    db.init_app(app)
    Migrate(app, db)
    CORS(app)

    register_error_handlers(app)
    register_request_id(app)
    register_routes(app)

    return app
