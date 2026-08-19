from fastapi.testclient import TestClient

from app.main import create_app


def test_health_reports_service_and_request_id() -> None:
    with TestClient(create_app()) as client:
        response = client.get("/api/v1/health", headers={"X-Request-ID": "health-check"})

    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "health-check"
    assert response.json() == {
        "status": "ok",
        "service": "digital-growth-os-api",
        "environment": "development",
    }


def test_readiness_is_explicit_when_database_is_not_configured() -> None:
    with TestClient(create_app()) as client:
        response = client.get("/api/v1/readiness")

    assert response.status_code == 503
    assert response.json()["status"] == "not_ready"
    assert response.json()["database_configured"] is False


def test_invalid_request_id_is_replaced() -> None:
    with TestClient(create_app()) as client:
        response = client.get("/api/v1/health", headers={"X-Request-ID": "invalid value"})

    assert response.status_code == 200
    assert response.headers["X-Request-ID"] != "invalid value"
