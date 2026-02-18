"""Schemas for the Deployment resource."""

import re

from marshmallow import Schema, fields, validate, validates, ValidationError

SEMVER_REGEX = re.compile(r"^v?\d+\.\d+\.\d+(-[\w.]+)?$")


class DeploymentCreateSchema(Schema):
    """Validates POST /api/deployments requests."""

    service_id = fields.String(required=True)
    environment_id = fields.String(required=True)
    version = fields.String(required=True, validate=validate.Length(min=1, max=50))
    initiated_by = fields.String(required=True, validate=validate.Length(min=1, max=100))
    metadata_json = fields.Dict(load_default=None)

    @validates("version")
    def validate_version(self, value: str) -> None:
        if not SEMVER_REGEX.match(value):
            raise ValidationError(
                "Version must follow semver format (e.g., 1.0.0, v2.1.3-beta.1)."
            )


class DeploymentActionSchema(Schema):
    """Validates action requests (approve, start, rollback)."""

    performed_by = fields.String(
        required=True, validate=validate.Length(min=1, max=100)
    )


class DeploymentCompleteSchema(Schema):
    """Validates POST /api/deployments/:id/complete requests."""

    performed_by = fields.String(
        required=True, validate=validate.Length(min=1, max=100)
    )
    success = fields.Boolean(required=True)


class DeploymentResponseSchema(Schema):
    """Serializes Deployment model to JSON response."""

    id = fields.String()
    service_id = fields.String()
    environment_id = fields.String()
    version = fields.String()
    status = fields.String()
    initiated_by = fields.String()
    approved_by = fields.String()
    started_at = fields.DateTime(format="iso")
    completed_at = fields.DateTime(format="iso")
    rollback_of_id = fields.String()
    metadata_json = fields.Dict()
    created_at = fields.DateTime(format="iso")
    updated_at = fields.DateTime(format="iso")

    service = fields.Nested("ServiceResponseSchema", only=("id", "name"))
    environment = fields.Nested(
        "EnvironmentResponseSchema", only=("id", "name", "promotion_order")
    )


class AuditLogResponseSchema(Schema):
    """Serializes AuditLog model to JSON response."""

    id = fields.String()
    deployment_id = fields.String()
    action = fields.String()
    performed_by = fields.String()
    details = fields.Dict()
    created_at = fields.DateTime(format="iso")
