"""Tests for the deployment state machine.

Verifies every valid transition succeeds and every invalid transition
is rejected with the correct error code.
"""

import pytest

from app.errors import InvalidTransitionError
from app.models.deployment import DeploymentStatus
from app.state_machine import validate_transition, is_terminal


class TestValidTransitions:
    """Every transition in the allowlist must succeed without error."""

    def test_pending_to_approved(self):
        validate_transition(DeploymentStatus.PENDING, DeploymentStatus.APPROVED)

    def test_pending_to_in_progress(self):
        validate_transition(DeploymentStatus.PENDING, DeploymentStatus.IN_PROGRESS)

    def test_approved_to_in_progress(self):
        validate_transition(DeploymentStatus.APPROVED, DeploymentStatus.IN_PROGRESS)

    def test_in_progress_to_success(self):
        validate_transition(DeploymentStatus.IN_PROGRESS, DeploymentStatus.SUCCESS)

    def test_in_progress_to_failed(self):
        validate_transition(DeploymentStatus.IN_PROGRESS, DeploymentStatus.FAILED)

    def test_success_to_rolled_back(self):
        validate_transition(DeploymentStatus.SUCCESS, DeploymentStatus.ROLLED_BACK)


class TestInvalidTransitions:
    """Every transition NOT in the allowlist must raise InvalidTransitionError."""

    def test_pending_to_success(self):
        with pytest.raises(InvalidTransitionError) as exc_info:
            validate_transition(DeploymentStatus.PENDING, DeploymentStatus.SUCCESS)
        assert exc_info.value.code == "INVALID_STATE_TRANSITION"

    def test_pending_to_failed(self):
        with pytest.raises(InvalidTransitionError):
            validate_transition(DeploymentStatus.PENDING, DeploymentStatus.FAILED)

    def test_approved_to_success(self):
        with pytest.raises(InvalidTransitionError):
            validate_transition(DeploymentStatus.APPROVED, DeploymentStatus.SUCCESS)

    def test_in_progress_to_approved(self):
        with pytest.raises(InvalidTransitionError):
            validate_transition(DeploymentStatus.IN_PROGRESS, DeploymentStatus.APPROVED)

    def test_success_to_in_progress(self):
        with pytest.raises(InvalidTransitionError):
            validate_transition(DeploymentStatus.SUCCESS, DeploymentStatus.IN_PROGRESS)

    def test_failed_to_success(self):
        with pytest.raises(InvalidTransitionError):
            validate_transition(DeploymentStatus.FAILED, DeploymentStatus.SUCCESS)

    def test_rolled_back_to_anything(self):
        with pytest.raises(InvalidTransitionError):
            validate_transition(DeploymentStatus.ROLLED_BACK, DeploymentStatus.PENDING)

    def test_error_details_include_allowed_targets(self):
        with pytest.raises(InvalidTransitionError) as exc_info:
            validate_transition(DeploymentStatus.PENDING, DeploymentStatus.ROLLED_BACK)
        details = exc_info.value.details
        assert "allowed_targets" in details
        assert "approved" in details["allowed_targets"]
        assert "in_progress" in details["allowed_targets"]


class TestTerminalStates:
    """Terminal states have no outgoing transitions."""

    def test_failed_is_terminal(self):
        assert is_terminal(DeploymentStatus.FAILED)

    def test_rolled_back_is_terminal(self):
        assert is_terminal(DeploymentStatus.ROLLED_BACK)

    def test_pending_is_not_terminal(self):
        assert not is_terminal(DeploymentStatus.PENDING)

    def test_success_is_not_terminal(self):
        assert not is_terminal(DeploymentStatus.SUCCESS)
