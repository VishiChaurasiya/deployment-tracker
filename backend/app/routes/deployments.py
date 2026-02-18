"""Routes for Deployment lifecycle management.

Each action endpoint (approve, start, complete, rollback) delegates to the
service layer which enforces business rules and state machine transitions.
"""

from flask import Blueprint, jsonify, request

from app.schemas import (
    DeploymentCreateSchema,
    DeploymentActionSchema,
    DeploymentCompleteSchema,
    DeploymentResponseSchema,
    AuditLogResponseSchema,
)
from app.services import deployment_service

deployments_bp = Blueprint("deployments", __name__)

_create_schema = DeploymentCreateSchema()
_action_schema = DeploymentActionSchema()
_complete_schema = DeploymentCompleteSchema()
_response_schema = DeploymentResponseSchema()
_response_list_schema = DeploymentResponseSchema(many=True)
_audit_schema = AuditLogResponseSchema(many=True)


@deployments_bp.route("/api/deployments", methods=["GET"])
def list_deployments():
    deployments = deployment_service.list_deployments(
        service_id=request.args.get("service_id"),
        environment_id=request.args.get("environment_id"),
        status=request.args.get("status"),
    )
    return jsonify(_response_list_schema.dump(deployments))


@deployments_bp.route("/api/deployments", methods=["POST"])
def create_deployment():
    data = _create_schema.load(request.get_json())
    deployment = deployment_service.create_deployment(data)
    return jsonify(_response_schema.dump(deployment)), 201


@deployments_bp.route("/api/deployments/<deployment_id>", methods=["GET"])
def get_deployment(deployment_id: str):
    deployment = deployment_service.get_deployment(deployment_id)
    result = _response_schema.dump(deployment)
    result["audit_logs"] = _audit_schema.dump(
        sorted(deployment.audit_logs, key=lambda a: a.created_at)
    )
    return jsonify(result)


@deployments_bp.route("/api/deployments/<deployment_id>/approve", methods=["POST"])
def approve_deployment(deployment_id: str):
    data = _action_schema.load(request.get_json())
    deployment = deployment_service.approve_deployment(
        deployment_id, data["performed_by"]
    )
    return jsonify(_response_schema.dump(deployment))


@deployments_bp.route("/api/deployments/<deployment_id>/start", methods=["POST"])
def start_deployment(deployment_id: str):
    data = _action_schema.load(request.get_json())
    deployment = deployment_service.start_deployment(
        deployment_id, data["performed_by"]
    )
    return jsonify(_response_schema.dump(deployment))


@deployments_bp.route("/api/deployments/<deployment_id>/complete", methods=["POST"])
def complete_deployment(deployment_id: str):
    data = _complete_schema.load(request.get_json())
    deployment = deployment_service.complete_deployment(
        deployment_id, data["performed_by"], data["success"]
    )
    return jsonify(_response_schema.dump(deployment))


@deployments_bp.route("/api/deployments/<deployment_id>/rollback", methods=["POST"])
def rollback_deployment(deployment_id: str):
    data = _action_schema.load(request.get_json())
    deployment = deployment_service.rollback_deployment(
        deployment_id, data["performed_by"]
    )
    return jsonify(_response_schema.dump(deployment))


@deployments_bp.route("/api/deployments/timeline", methods=["GET"])
def deployment_timeline():
    limit = request.args.get("limit", 20, type=int)
    logs = deployment_service.get_timeline(limit=min(limit, 100))
    return jsonify(_audit_schema.dump(logs))
