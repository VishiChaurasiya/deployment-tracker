"""Schemas for the Service resource."""

import re

from marshmallow import Schema, fields, validate, validates, ValidationError


class ServiceCreateSchema(Schema):
    """Validates POST /api/services requests."""

    name = fields.String(
        required=True,
        validate=validate.Length(min=1, max=100),
    )
    description = fields.String(
        load_default=None,
        validate=validate.Length(max=500),
    )
    repository_url = fields.String(
        load_default=None,
        validate=validate.Length(max=500),
    )

    @validates("name")
    def validate_name(self, value: str) -> None:
        if not re.match(r"^[a-zA-Z0-9][a-zA-Z0-9_-]*$", value):
            raise ValidationError(
                "Name must start with alphanumeric and contain only "
                "letters, digits, hyphens, and underscores."
            )


class ServiceResponseSchema(Schema):
    """Serializes Service model to JSON response."""

    id = fields.String()
    name = fields.String()
    description = fields.String()
    repository_url = fields.String()
    created_at = fields.DateTime(format="iso")
    updated_at = fields.DateTime(format="iso")
