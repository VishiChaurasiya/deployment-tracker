"""Global error handler that converts exceptions to structured JSON responses.

Every error response follows a consistent format:
{
    "error": {
        "code": "MACHINE_READABLE_CODE",
        "message": "Human-readable explanation",
        "details": { ... }
    }
}
"""

import logging

from flask import Flask, jsonify
from marshmallow import ValidationError as MarshmallowValidationError

from app.errors import AppError

logger = logging.getLogger(__name__)


def register_error_handlers(app: Flask) -> None:
    """Attach error handlers to the Flask app."""

    @app.errorhandler(AppError)
    def handle_app_error(error: AppError):
        logger.warning(
            "AppError: code=%s message=%s", error.code, error.message
        )
        return jsonify(error.to_dict()), error.status_code

    @app.errorhandler(MarshmallowValidationError)
    def handle_validation_error(error: MarshmallowValidationError):
        logger.warning("Validation error: %s", error.messages)
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request validation failed",
                "details": error.messages,
            }
        }), 422

    @app.errorhandler(404)
    def handle_not_found(_error):
        return jsonify({
            "error": {
                "code": "NOT_FOUND",
                "message": "The requested resource was not found",
                "details": {},
            }
        }), 404

    @app.errorhandler(500)
    def handle_internal_error(error):
        logger.exception("Unhandled server error: %s", error)
        return jsonify({
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "An unexpected error occurred",
                "details": {},
            }
        }), 500
