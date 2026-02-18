"""Middleware that adds a unique request ID to every response.

The request ID enables end-to-end tracing: clients receive it in the
X-Request-ID header and can reference it when reporting issues.
"""

import uuid

from flask import Flask, g, request


def register_request_id(app: Flask) -> None:
    """Attach request-ID middleware to the Flask app."""

    @app.before_request
    def set_request_id():
        g.request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))

    @app.after_request
    def add_request_id_header(response):
        response.headers["X-Request-ID"] = g.get("request_id", "unknown")
        return response
