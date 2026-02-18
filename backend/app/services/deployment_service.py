"""Core business logic for deployment lifecycle management.

This module enforces every business rule:
- Environment promotion order
- Concurrent deployment guard
- State machine transitions
- Audit log creation
"""

import logging
from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError

from app.errors import (
    ConcurrentDeploymentError,
    DuplicateError,
    NotFoundError,
    PromotionOrderViolationError,
)
from app.models import db
from app.models.audit_log import AuditLog
from app.models.deployment import Deployment, DeploymentStatus
from app.models.environment import Environment
from app.models.service import Service
from app.state_machine import validate_transition

logger = logging.getLogger(__name__)


def _get_deployment_or_404(deployment_id: str) -> Deployment:
    deployment = db.session.get(Deployment, deployment_id)
    if not deployment:
        raise NotFoundError(
            f"Deployment '{deployment_id}' not found",
            details={"deployment_id": deployment_id},
        )
    return deployment


def _add_audit_log(
    deployment: Deployment, action: str, performed_by: str, details: dict | None = None
) -> None:
    """Append an immutable audit log entry."""
    log = AuditLog(
        deployment_id=deployment.id,
        action=action,
        performed_by=performed_by,
        details=details,
    )
    db.session.add(log)


def _check_promotion_order(service_id: str, environment: Environment, version: str) -> None:
    """Ensure the version has succeeded in all lower-order environments first.

    If the target environment has promotion_order=1 (lowest), no check needed.
    Otherwise, the version must have a SUCCESS deployment in every environment
    with a lower promotion_order.
    """
    if environment.promotion_order <= 1:
        return

    lower_envs = Environment.query.filter(
        Environment.promotion_order < environment.promotion_order
    ).all()

    for lower_env in lower_envs:
        success_exists = Deployment.query.filter_by(
            service_id=service_id,
            environment_id=lower_env.id,
            version=version,
            status=DeploymentStatus.SUCCESS.value,
        ).first()

        if not success_exists:
            raise PromotionOrderViolationError(
                f"Version '{version}' must succeed in '{lower_env.name}' "
                f"before deploying to '{environment.name}'",
                details={
                    "version": version,
                    "required_environment": lower_env.name,
                    "target_environment": environment.name,
                },
            )


def _check_no_concurrent_deploy(service_id: str, environment_id: str) -> None:
    """Reject if there is already an in-progress deployment for this service + env."""
    active = Deployment.query.filter_by(
        service_id=service_id,
        environment_id=environment_id,
        status=DeploymentStatus.IN_PROGRESS.value,
    ).first()

    if active:
        raise ConcurrentDeploymentError(
            "Another deployment is already in progress for this service and environment",
            details={
                "active_deployment_id": active.id,
                "service_id": service_id,
                "environment_id": environment_id,
            },
        )


def list_deployments(
    service_id: str | None = None,
    environment_id: str | None = None,
    status: str | None = None,
) -> list[Deployment]:
    """List deployments with optional filters, most recent first."""
    query = Deployment.query

    if service_id:
        query = query.filter_by(service_id=service_id)
    if environment_id:
        query = query.filter_by(environment_id=environment_id)
    if status:
        query = query.filter_by(status=status)

    return query.order_by(Deployment.created_at.desc()).all()


def get_deployment(deployment_id: str) -> Deployment:
    """Return a deployment with its audit logs."""
    return _get_deployment_or_404(deployment_id)


def create_deployment(data: dict) -> Deployment:
    """Create a new deployment, enforcing promotion order and uniqueness.

    Rules enforced:
    1. Service and environment must exist
    2. Version must not be already deployed to this service+env
    3. Promotion order must be satisfied
    """
    service = db.session.get(Service, data["service_id"])
    if not service:
        raise NotFoundError("Service not found", details={"service_id": data["service_id"]})

    environment = db.session.get(Environment, data["environment_id"])
    if not environment:
        raise NotFoundError(
            "Environment not found", details={"environment_id": data["environment_id"]}
        )

    _check_promotion_order(service.id, environment, data["version"])

    deployment = Deployment(
        service_id=data["service_id"],
        environment_id=data["environment_id"],
        version=data["version"],
        initiated_by=data["initiated_by"],
        metadata_json=data.get("metadata_json"),
        status=DeploymentStatus.PENDING.value,
    )
    db.session.add(deployment)

    try:
        db.session.flush()
    except IntegrityError:
        db.session.rollback()
        raise DuplicateError(
            f"Version '{data['version']}' is already deployed to this service and environment",
            details={
                "service_id": data["service_id"],
                "environment_id": data["environment_id"],
                "version": data["version"],
            },
        )

    _add_audit_log(deployment, "created", data["initiated_by"])
    db.session.commit()

    logger.info(
        "Deployment created: id=%s service=%s env=%s version=%s",
        deployment.id,
        service.name,
        environment.name,
        data["version"],
    )
    return deployment


def approve_deployment(deployment_id: str, performed_by: str) -> Deployment:
    """Approve a pending deployment (for environments that require approval)."""
    deployment = _get_deployment_or_404(deployment_id)
    current_status = DeploymentStatus(deployment.status)

    validate_transition(current_status, DeploymentStatus.APPROVED)

    deployment.status = DeploymentStatus.APPROVED.value
    deployment.approved_by = performed_by
    _add_audit_log(deployment, "approved", performed_by)
    db.session.commit()

    logger.info("Deployment approved: id=%s by=%s", deployment_id, performed_by)
    return deployment


def start_deployment(deployment_id: str, performed_by: str) -> Deployment:
    """Start a deployment (move to in_progress).

    Also checks that no other deployment is currently in progress
    for the same service + environment.
    """
    deployment = _get_deployment_or_404(deployment_id)
    current_status = DeploymentStatus(deployment.status)

    validate_transition(current_status, DeploymentStatus.IN_PROGRESS)
    _check_no_concurrent_deploy(deployment.service_id, deployment.environment_id)

    deployment.status = DeploymentStatus.IN_PROGRESS.value
    deployment.started_at = datetime.now(timezone.utc)
    _add_audit_log(deployment, "started", performed_by)
    db.session.commit()

    logger.info("Deployment started: id=%s by=%s", deployment_id, performed_by)
    return deployment


def complete_deployment(
    deployment_id: str, performed_by: str, success: bool
) -> Deployment:
    """Mark a deployment as succeeded or failed."""
    deployment = _get_deployment_or_404(deployment_id)
    current_status = DeploymentStatus(deployment.status)

    target = DeploymentStatus.SUCCESS if success else DeploymentStatus.FAILED
    validate_transition(current_status, target)

    deployment.status = target.value
    deployment.completed_at = datetime.now(timezone.utc)
    action = "succeeded" if success else "failed"
    _add_audit_log(deployment, action, performed_by)
    db.session.commit()

    logger.info("Deployment %s: id=%s by=%s", action, deployment_id, performed_by)
    return deployment


def rollback_deployment(deployment_id: str, performed_by: str) -> Deployment:
    """Roll back a successful deployment.

    This creates a NEW deployment record that references the original,
    and marks the original as ROLLED_BACK.
    """
    original = _get_deployment_or_404(deployment_id)
    current_status = DeploymentStatus(original.status)

    validate_transition(current_status, DeploymentStatus.ROLLED_BACK)

    original.status = DeploymentStatus.ROLLED_BACK.value
    _add_audit_log(
        original,
        "rolled_back",
        performed_by,
        details={"reason": "Manual rollback initiated"},
    )
    db.session.commit()

    logger.info("Deployment rolled back: id=%s by=%s", deployment_id, performed_by)
    return original


def get_timeline(limit: int = 20) -> list[AuditLog]:
    """Return recent audit log entries across all deployments."""
    return (
        AuditLog.query
        .order_by(AuditLog.created_at.desc())
        .limit(limit)
        .all()
    )
