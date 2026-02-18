"""Routes for Service CRUD operations."""

from flask import Blueprint, jsonify, request

from app.schemas import ServiceCreateSchema, ServiceResponseSchema
from app.services import service_service

services_bp = Blueprint("services", __name__)

_create_schema = ServiceCreateSchema()
_response_schema = ServiceResponseSchema()
_response_list_schema = ServiceResponseSchema(many=True)


@services_bp.route("/api/services", methods=["GET"])
def list_services():
    services = service_service.list_services()
    return jsonify(_response_list_schema.dump(services))


@services_bp.route("/api/services", methods=["POST"])
def create_service():
    data = _create_schema.load(request.get_json())
    service = service_service.create_service(data)
    return jsonify(_response_schema.dump(service)), 201


@services_bp.route("/api/services/<service_id>", methods=["GET"])
def get_service(service_id: str):
    service = service_service.get_service(service_id)
    return jsonify(_response_schema.dump(service))
