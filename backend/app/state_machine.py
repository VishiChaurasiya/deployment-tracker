"""Deployment state machine — single source of truth for allowed transitions.

The transition table is an explicit allowlist: any transition not listed here
is rejected with an InvalidTransitionError.  This makes the system predictable
and easy to audit.
"""

from app.errors import InvalidTransitionError
from app.models.deployment import DeploymentStatus

TRANSITIONS: dict[DeploymentStatus, list[DeploymentStatus]] = {
    DeploymentStatus.PENDING: [
        DeploymentStatus.APPROVED,
        DeploymentStatus.IN_PROGRESS,
    ],
    DeploymentStatus.APPROVED: [
        DeploymentStatus.IN_PROGRESS,
    ],
    DeploymentStatus.IN_PROGRESS: [
        DeploymentStatus.SUCCESS,
        DeploymentStatus.FAILED,
    ],
    DeploymentStatus.SUCCESS: [
        DeploymentStatus.ROLLED_BACK,
    ],
    DeploymentStatus.FAILED: [],
    DeploymentStatus.ROLLED_BACK: [],
}


def validate_transition(
    current: DeploymentStatus, target: DeploymentStatus
) -> None:
    """Raise InvalidTransitionError if the transition is not allowed."""
    allowed = TRANSITIONS.get(current, [])
    if target not in allowed:
        raise InvalidTransitionError(
            f"Cannot transition from '{current.value}' to '{target.value}'",
            details={
                "current_status": current.value,
                "target_status": target.value,
                "allowed_targets": [s.value for s in allowed],
            },
        )


def is_terminal(status: DeploymentStatus) -> bool:
    """Return True if the status has no outgoing transitions."""
    return len(TRANSITIONS.get(status, [])) == 0
