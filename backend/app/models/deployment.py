"""Deployment model — tracks a single deployment of a service version to an environment.

The status field follows a strict state machine defined in app.state_machine.
"""

import enum
import uuid
from datetime import datetime, timezone

from app.models import db


class DeploymentStatus(str, enum.Enum):
    """Allowed deployment statuses.

    Using str mixin so the value serializes cleanly to JSON.
    """

    PENDING = "pending"
    APPROVED = "approved"
    IN_PROGRESS = "in_progress"
    SUCCESS = "success"
    FAILED = "failed"
    ROLLED_BACK = "rolled_back"


class Deployment(db.Model):
    __tablename__ = "deployments"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    service_id = db.Column(
        db.String(36), db.ForeignKey("services.id", ondelete="RESTRICT"), nullable=False
    )
    environment_id = db.Column(
        db.String(36),
        db.ForeignKey("environments.id", ondelete="RESTRICT"),
        nullable=False,
    )
    version = db.Column(db.String(50), nullable=False)
    status = db.Column(
        db.String(20), nullable=False, default=DeploymentStatus.PENDING.value
    )
    initiated_by = db.Column(db.String(100), nullable=False)
    approved_by = db.Column(db.String(100), nullable=True)
    started_at = db.Column(db.DateTime, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    rollback_of_id = db.Column(
        db.String(36), db.ForeignKey("deployments.id"), nullable=True
    )
    metadata_json = db.Column(db.JSON, nullable=True)
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    __table_args__ = (
        db.UniqueConstraint(
            "service_id", "environment_id", "version", name="uq_service_env_version"
        ),
    )

    service = db.relationship("Service", back_populates="deployments")
    environment = db.relationship("Environment", back_populates="deployments")
    audit_logs = db.relationship(
        "AuditLog", back_populates="deployment", cascade="all, delete-orphan"
    )
    rollback_of = db.relationship("Deployment", remote_side=[id], uselist=False)

    def __repr__(self) -> str:
        return f"<Deployment {self.service_id}@{self.version} -> {self.status}>"
