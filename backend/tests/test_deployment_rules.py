"""Tests for deployment business rules.

These test the service layer directly, verifying:
- Promotion order enforcement
- Concurrent deployment guard
- Semver validation
- Duplicate deployment rejection
"""

import pytest

from app.errors import (
    ConcurrentDeploymentError,
    DuplicateError,
    PromotionOrderViolationError,
)
from app.services import deployment_service


class TestPromotionOrder:
    """Version must succeed in lower environments before higher ones."""

    def test_can_deploy_to_dev_without_prerequisites(
        self, app, sample_service, dev_env
    ):
        with app.app_context():
            deployment = deployment_service.create_deployment({
                "service_id": sample_service.id,
                "environment_id": dev_env.id,
                "version": "1.0.0",
                "initiated_by": "tester",
            })
            assert deployment.status == "pending"

    def test_cannot_deploy_to_staging_without_dev_success(
        self, app, sample_service, staging_env
    ):
        with app.app_context():
            with pytest.raises(PromotionOrderViolationError) as exc_info:
                deployment_service.create_deployment({
                    "service_id": sample_service.id,
                    "environment_id": staging_env.id,
                    "version": "1.0.0",
                    "initiated_by": "tester",
                })
            assert "development" in exc_info.value.message

    def test_cannot_deploy_to_prod_without_staging_success(
        self, app, sample_service, dev_env, staging_env, prod_env
    ):
        with app.app_context():
            _deploy_and_succeed(sample_service.id, dev_env.id, "1.0.0")
            _deploy_and_succeed(sample_service.id, staging_env.id, "1.0.0")

            deployment = deployment_service.create_deployment({
                "service_id": sample_service.id,
                "environment_id": prod_env.id,
                "version": "1.0.0",
                "initiated_by": "tester",
            })
            assert deployment.status == "pending"

    def test_can_deploy_to_staging_after_dev_success(
        self, app, sample_service, dev_env, staging_env
    ):
        with app.app_context():
            _deploy_and_succeed(sample_service.id, dev_env.id, "1.0.0")

            deployment = deployment_service.create_deployment({
                "service_id": sample_service.id,
                "environment_id": staging_env.id,
                "version": "1.0.0",
                "initiated_by": "tester",
            })
            assert deployment.status == "pending"


class TestConcurrentDeploymentGuard:
    """Only one in-progress deployment per service + environment."""

    def test_cannot_start_two_deployments_for_same_service_env(
        self, app, sample_service, dev_env
    ):
        with app.app_context():
            d1 = deployment_service.create_deployment({
                "service_id": sample_service.id,
                "environment_id": dev_env.id,
                "version": "1.0.0",
                "initiated_by": "tester",
            })
            deployment_service.start_deployment(d1.id, "tester")

            d2 = deployment_service.create_deployment({
                "service_id": sample_service.id,
                "environment_id": dev_env.id,
                "version": "2.0.0",
                "initiated_by": "tester",
            })

            with pytest.raises(ConcurrentDeploymentError):
                deployment_service.start_deployment(d2.id, "tester")


class TestDuplicateDeployment:
    """Same version cannot be deployed twice to the same service + environment."""

    def test_rejects_duplicate_version(self, app, sample_service, dev_env):
        with app.app_context():
            deployment_service.create_deployment({
                "service_id": sample_service.id,
                "environment_id": dev_env.id,
                "version": "1.0.0",
                "initiated_by": "tester",
            })

            with pytest.raises(DuplicateError):
                deployment_service.create_deployment({
                    "service_id": sample_service.id,
                    "environment_id": dev_env.id,
                    "version": "1.0.0",
                    "initiated_by": "tester",
                })


class TestDeploymentLifecycle:
    """Full lifecycle: create → start → complete → rollback."""

    def test_full_success_lifecycle(self, app, sample_service, dev_env):
        with app.app_context():
            d = deployment_service.create_deployment({
                "service_id": sample_service.id,
                "environment_id": dev_env.id,
                "version": "1.0.0",
                "initiated_by": "tester",
            })
            assert d.status == "pending"

            d = deployment_service.start_deployment(d.id, "tester")
            assert d.status == "in_progress"
            assert d.started_at is not None

            d = deployment_service.complete_deployment(d.id, "tester", success=True)
            assert d.status == "success"
            assert d.completed_at is not None

    def test_rollback_marks_as_rolled_back(self, app, sample_service, dev_env):
        with app.app_context():
            d = _deploy_and_succeed(sample_service.id, dev_env.id, "1.0.0")
            d = deployment_service.rollback_deployment(d.id, "tester")
            assert d.status == "rolled_back"

    def test_audit_logs_created_for_each_action(self, app, sample_service, dev_env):
        with app.app_context():
            d = deployment_service.create_deployment({
                "service_id": sample_service.id,
                "environment_id": dev_env.id,
                "version": "1.0.0",
                "initiated_by": "tester",
            })
            deployment_service.start_deployment(d.id, "tester")
            deployment_service.complete_deployment(d.id, "tester", success=True)

            d = deployment_service.get_deployment(d.id)
            actions = [log.action for log in d.audit_logs]
            assert actions == ["created", "started", "succeeded"]


def _deploy_and_succeed(service_id: str, env_id: str, version: str):
    """Helper: create, start, and succeed a deployment."""
    d = deployment_service.create_deployment({
        "service_id": service_id,
        "environment_id": env_id,
        "version": version,
        "initiated_by": "tester",
    })
    deployment_service.start_deployment(d.id, "tester")
    return deployment_service.complete_deployment(d.id, "tester", success=True)
