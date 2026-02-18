"""Environment model — represents a deployment target (dev, staging, production).

Environments have a promotion_order that enforces the deployment pipeline:
a version must succeed in lower-order environments before higher ones.
"""

import uuid
from datetime import datetime, timezone

from app.models import db


class Environment(db.Model):
    __tablename__ = "environments"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(50), unique=True, nullable=False, index=True)
    promotion_order = db.Column(db.Integer, unique=True, nullable=False)
    requires_approval = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    deployments = db.relationship(
        "Deployment", back_populates="environment", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Environment {self.name} (order={self.promotion_order})>"
