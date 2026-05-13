import pytest
from fastapi.testclient import TestClient


# Note: Import app after conftest sets up mocks
# This test requires the app to be importable


class TestHealthEndpoint:
    """Test health check endpoint."""

    def test_health_returns_200(self):
        """Test health endpoint returns 200."""
        # Import here to avoid circular imports
        from app.main import app
        client = TestClient(app)
        response = client.get("/v1/health")

        assert response.status_code == 200

    def test_health_response_schema(self):
        """Test health response has required fields."""
        from app.main import app
        client = TestClient(app)
        response = client.get("/v1/health")

        data = response.json()

        assert "status" in data
        assert "model_version" in data
        assert "uptime_seconds" in data
        assert "environment" in data
        assert "timestamp" in data
        assert data["status"] == "healthy"


class TestRootEndpoint:
    """Test root endpoint."""

    def test_root_returns_info(self):
        """Test root endpoint returns service info."""
        from app.main import app
        client = TestClient(app)
        response = client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert data["service"] == "FraudLens"
        assert "version" in data


class TestTransactionScoring:
    """Test transaction scoring endpoint."""

    def test_score_requires_auth(self):
        """Test that score endpoint requires API key."""
        from app.main import app
        client = TestClient(app)

        response = client.post("/v1/score", json={
            "transaction_id": "txn_test",
            "amount": 100.0,
            "currency": "USD",
            "merchant_id": "merch_123",
            "timestamp": "2026-05-13T10:00:00Z"
        })

        # Should fail with 403 (missing API key)
        assert response.status_code == 403


class TestAuditEndpoint:
    """Test audit retrieval endpoint."""

    def test_audit_requires_auth(self):
        """Test audit endpoint requires API key."""
        from app.main import app
        client = TestClient(app)

        response = client.get("/v1/audit/log_abc123")

        # Should fail with 403 (missing API key)
        assert response.status_code == 403