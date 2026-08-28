"""Tests for the DeployFlow API."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_identifies_deployflow() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"name": "DeployFlow"}


def test_health_returns_healthy_status() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_version_returns_configured_version() -> None:
    response = client.get("/version")

    assert response.status_code == 200
    assert response.json() == {"version": "0.1.0"}
