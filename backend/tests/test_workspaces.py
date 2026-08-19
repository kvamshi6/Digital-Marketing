from pathlib import Path

from fastapi.testclient import TestClient

from app.main import create_app
from tests.auth_helpers import TEST_AUTH_SECRET, provision_test_user


def test_product_creation_is_workspace_scoped_and_audited(tmp_path: Path) -> None:
    database_url = f"sqlite+aiosqlite:///{tmp_path / 'workspace-test.db'}"
    with TestClient(
        create_app(database_url=database_url, initialize_schema_for_tests=True, auth_secret=TEST_AUTH_SECRET)
    ) as client:
        headers = provision_test_user(client, "owner@example.test")
        first_workspace = client.post("/api/v1/workspaces", json={"name": "First workspace"}, headers=headers)
        second_workspace = client.post("/api/v1/workspaces", json={"name": "Second workspace"}, headers=headers)
        assert first_workspace.status_code == 201
        assert second_workspace.status_code == 201

        first_workspace_id = first_workspace.json()["id"]
        second_workspace_id = second_workspace.json()["id"]
        product = client.post(
            f"/api/v1/workspaces/{first_workspace_id}/products",
            json={
                "name": "Analytics platform",
                "description": "A privacy-respecting product analytics platform.",
                "website_url": "https://example.com",
                "target_audience": "Product teams",
            },
            headers={**headers, "X-Request-ID": "product-create"},
        )
        assert product.status_code == 201
        assert product.json()["workspace_id"] == first_workspace_id
        assert product.json()["status"] == "draft"

        first_products = client.get(f"/api/v1/workspaces/{first_workspace_id}/products", headers=headers)
        second_products = client.get(f"/api/v1/workspaces/{second_workspace_id}/products", headers=headers)
        assert [item["id"] for item in first_products.json()] == [product.json()["id"]]
        assert second_products.json() == []

        events = client.get(f"/api/v1/workspaces/{first_workspace_id}/audit-events", headers=headers)
        assert events.status_code == 200
        assert [event["action"] for event in events.json()] == [
            "workspace.created",
            "product.created",
        ]
        assert events.json()[-1]["request_id"] == "product-create"
        assert events.json()[-1]["actor_type"] == "user"
        assert events.json()[-1]["actor_id"] is not None

        other_headers = provision_test_user(client, "other@example.test")
        denied_products = client.get(
            f"/api/v1/workspaces/{first_workspace_id}/products", headers=other_headers
        )
        denied_audit = client.get(
            f"/api/v1/workspaces/{first_workspace_id}/audit-events", headers=other_headers
        )
        assert denied_products.status_code == 403
        assert denied_audit.status_code == 403


def test_product_requires_an_existing_workspace(tmp_path: Path) -> None:
    database_url = f"sqlite+aiosqlite:///{tmp_path / 'missing-workspace-test.db'}"
    with TestClient(
        create_app(database_url=database_url, initialize_schema_for_tests=True, auth_secret=TEST_AUTH_SECRET)
    ) as client:
        headers = provision_test_user(client, "owner@example.test")
        response = client.post(
            "/api/v1/workspaces/not-a-workspace/products",
            json={
                "name": "Analytics platform",
                "description": "A privacy-respecting product analytics platform.",
            }, headers=headers,
        )

    assert response.status_code == 404


def test_workspace_routes_fail_closed_without_auth_configuration(tmp_path: Path) -> None:
    database_url = f"sqlite+aiosqlite:///{tmp_path / 'auth-unconfigured-test.db'}"
    with TestClient(
        create_app(database_url=database_url, initialize_schema_for_tests=True)
    ) as client:
        response = client.post("/api/v1/workspaces", json={"name": "No auth workspace"})

    assert response.status_code == 503
    assert response.json()["detail"] == "Authentication is not configured"
