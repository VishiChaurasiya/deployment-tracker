"""Routes for Environment read operations.

Environments are seeded, not user-created, so only GET is exposed.
"""

from flask import Blueprint, jsonify

from app.models.environment import Environment
from app.schemas import EnvironmentResponseSchema

environments_bp = Blueprint("environments", __name__)

_response_schema = EnvironmentResponseSchema(many=True)


@environments_bp.route("/api/environments", methods=["GET"])
def list_environments():
    environments = Environment.query.order_by(Environment.promotion_order).all()
    return jsonify(_response_schema.dump(environments))
