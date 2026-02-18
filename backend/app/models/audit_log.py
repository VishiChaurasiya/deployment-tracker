"""AuditLog model — immutable record of every deployment action.

Audit logs are append-only: no updates, no deletes.  They provide a
complete history for debugging and compliance.
"""

import uuid
from datetime import datetime, timezone

from app.models import db


class AuditLog(db.Model):
    __tablename__ = "audit_logs"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    deployment_id = db.Column(
        db.String(36),
        db.ForeignKey("deployments.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    action = db.Column(db.String(30), nullable=False)
    performed_by = db.Column(db.String(100), nullable=False)
    details = db.Column(db.JSON, nullable=True)
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    deployment = db.relationship("Deployment", back_populates="audit_logs")

    def __repr__(self) -> str:
        return f"<AuditLog {self.action} on {self.deployment_id}>"
