"""Schemas for the Environment resource."""

from marshmallow import Schema, fields


class EnvironmentResponseSchema(Schema):
    """Serializes Environment model to JSON response."""

    id = fields.String()
    name = fields.String()
    promotion_order = fields.Integer()
    requires_approval = fields.Boolean()
    created_at = fields.DateTime(format="iso")
