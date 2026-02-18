"""API integration tests.

These test the full HTTP request/response cycle including:
- Correct status codes
- Structured error format
- Schema validation
- Content-Type headers
"""

import json


class TestHealthEndpoint:
    def test_health_returns_200(self, client):
        resp = client.get("/api/health")
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["status"] == "healthy"
        assert data["checks"]["database"] == "connected"

    def test_health_has_request_id(self, client):
        resp = client.get("/api/health")
        assert "X-Request-ID" in resp.headers


class TestServicesAPI:
    def test_list_services_empty(self, client):
        resp = client.get("/api/services")
        assert resp.status_code == 200
        assert resp.get_json() == []

    def test_create_service(self, client):
        resp = client.post(
            "/api/services",
            json={"name": "my-service", "description": "Test service"},
        )
        assert resp.status_code == 201
        data = resp.get_json()
        assert data["name"] == "my-service"
        assert "id" in data

    def test_create_service_invalid_name(self, client):
        resp = client.post(
            "/api/services",
            json={"name": "invalid name with spaces"},
        )
        assert resp.status_code == 422
        data = resp.get_json()
        assert data["error"]["code"] == "VALIDATION_ERROR"

    def test_create_duplicate_service(self, client):
        client.post("/api/services", json={"name": "dup-service"})
        resp = client.post("/api/services", json={"name": "dup-service"})
        assert resp.status_code == 409
        assert resp.get_json()["error"]["code"] == "DUPLICATE_RESOURCE"

    def test_get_service_not_found(self, client):
        resp = client.get("/api/services/nonexistent-id")
        assert resp.status_code == 404


class TestDeploymentsAPI:
    def _create_service(self, client):
        resp = client.post(
            "/api/services",
            json={"name": "deploy-test-svc"},
        )
        return resp.get_json()["id"]

    def _get_dev_env_id(self, client):
        resp = client.get("/api/environments")
        envs = resp.get_json()
        return next(e["id"] for e in envs if e["name"] == "development")

    def test_create_deployment(self, client):
        svc_id = self._create_service(client)
        env_id = self._get_dev_env_id(client)

        resp = client.post("/api/deployments", json={
            "service_id": svc_id,
            "environment_id": env_id,
            "version": "1.0.0",
            "initiated_by": "tester",
        })
        assert resp.status_code == 201
        data = resp.get_json()
        assert data["status"] == "pending"
        assert data["version"] == "1.0.0"

    def test_create_deployment_invalid_semver(self, client):
        svc_id = self._create_service(client)
        env_id = self._get_dev_env_id(client)

        resp = client.post("/api/deployments", json={
            "service_id": svc_id,
            "environment_id": env_id,
            "version": "not-a-version",
            "initiated_by": "tester",
        })
        assert resp.status_code == 422

    def test_deployment_lifecycle_via_api(self, client):
        svc_id = self._create_service(client)
        env_id = self._get_dev_env_id(client)

        resp = client.post("/api/deployments", json={
            "service_id": svc_id,
            "environment_id": env_id,
            "version": "1.0.0",
            "initiated_by": "tester",
        })
        deploy_id = resp.get_json()["id"]

        resp = client.post(
            f"/api/deployments/{deploy_id}/start",
            json={"performed_by": "tester"},
        )
        assert resp.get_json()["status"] == "in_progress"

        resp = client.post(
            f"/api/deployments/{deploy_id}/complete",
            json={"performed_by": "tester", "success": True},
        )
        assert resp.get_json()["status"] == "success"

    def test_get_deployment_with_audit_trail(self, client):
        svc_id = self._create_service(client)
        env_id = self._get_dev_env_id(client)

        resp = client.post("/api/deployments", json={
            "service_id": svc_id,
            "environment_id": env_id,
            "version": "1.0.0",
            "initiated_by": "tester",
        })
        deploy_id = resp.get_json()["id"]

        resp = client.get(f"/api/deployments/{deploy_id}")
        data = resp.get_json()
        assert "audit_logs" in data
        assert len(data["audit_logs"]) == 1
        assert data["audit_logs"][0]["action"] == "created"


class TestEnvironmentsAPI:
    def test_list_environments(self, client):
        resp = client.get("/api/environments")
        assert resp.status_code == 200
        envs = resp.get_json()
        assert len(envs) == 3
        names = [e["name"] for e in envs]
        assert names == ["development", "staging", "production"]
