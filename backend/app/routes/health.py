"""Health check endpoint — verifies API and database connectivity."""

from flask import Blueprint, jsonify
from sqlalchemy import text

from app.models import db

health_bp = Blueprint("health", __name__)


@health_bp.route("/api/health", methods=["GET"])
def health_check():
    """Return health status including database connectivity."""
    db_ok = False
    try:
        db.session.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        pass

    status = "healthy" if db_ok else "degraded"
    http_code = 200 if db_ok else 503

    return jsonify({
        "status": status,
        "checks": {
            "database": "connected" if db_ok else "disconnected",
        },
    }), http_code
