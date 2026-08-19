from pathlib import Path

from fastapi.testclient import TestClient

from app.main import create_app
from tests.auth_helpers import TEST_AUTH_SECRET, provision_test_user


def create_workspace_and_product(
    client: TestClient, headers: dict[str, str]
) -> tuple[str, str]:
    workspace = client.post(
        "/api/v1/workspaces",
        json={"name": "Brand profile workspace"},
        headers=headers,
    )
    assert workspace.status_code == 201
    workspace_id = workspace.json()["id"]
    product = client.post(
        f"/api/v1/workspaces/{workspace_id}/products",
        json={
            "name": "Growth analytics",
            "description": "Privacy-respecting analytics for product teams.",
        },
        headers=headers,
    )
    assert product.status_code == 201
    return workspace_id, product.json()["id"]


def test_brand_profile_upsert_retrieval_and_audit_context(tmp_path: Path) -> None:
    database_url = f"sqlite+aiosqlite:///{tmp_path / 'brand-profile-test.db'}"
    with TestClient(
        create_app(
            database_url=database_url,
            initialize_schema_for_tests=True,
            auth_secret=TEST_AUTH_SECRET,
        )
    ) as client:
        headers = provision_test_user(client, "brand-owner@example.test")
        workspace_id, product_id = create_workspace_and_product(client, headers)
        profile_path = (
            f"/api/v1/workspaces/{workspace_id}/products/{product_id}/brand-profile"
        )
        created = client.put(
            profile_path,
            json={
                "brand_name": "Signalboard",
                "positioning": "Privacy-first product analytics for growing software teams.",
                "voice": "Clear, practical, and evidence-led.",
            },
            headers={**headers, "X-Request-ID": "brand-profile-create"},
        )
        assert created.status_code == 200
        assert created.json()["product_id"] == product_id

        retrieved = client.get(profile_path, headers=headers)
        assert retrieved.status_code == 200
        assert retrieved.json()["id"] == created.json()["id"]
        assert retrieved.json()["brand_name"] == "Signalboard"

        updated = client.put(
            profile_path,
            json={
                "brand_name": "Signalboard",
                "positioning": "Privacy-first product analytics for growing software teams.",
                "voice": "Direct, calm, and evidence-led.",
            },
            headers={**headers, "X-Request-ID": "brand-profile-update"},
        )
        assert updated.status_code == 200
        assert updated.json()["id"] == created.json()["id"]
        assert updated.json()["voice"] == "Direct, calm, and evidence-led."

        events = client.get(
            f"/api/v1/workspaces/{workspace_id}/audit-events", headers=headers
        )
        assert events.status_code == 200
        brand_events = [
            event for event in events.json() if event["entity_type"] == "brand_profile"
        ]
        assert [event["action"] for event in brand_events] == [
            "brand_profile.created",
            "brand_profile.updated",
        ]
        assert brand_events[-1]["request_id"] == "brand-profile-update"
        assert brand_events[-1]["actor_type"] == "user"
        assert brand_events[-1]["actor_id"] is not None


def test_brand_profile_validation_and_cross_workspace_access_are_denied(tmp_path: Path) -> None:
    database_url = f"sqlite+aiosqlite:///{tmp_path / 'brand-profile-access-test.db'}"
    with TestClient(
        create_app(
            database_url=database_url,
            initialize_schema_for_tests=True,
            auth_secret=TEST_AUTH_SECRET,
        )
    ) as client:
        owner_headers = provision_test_user(client, "brand-owner@example.test")
        workspace_id, product_id = create_workspace_and_product(client, owner_headers)
        profile_path = (
            f"/api/v1/workspaces/{workspace_id}/products/{product_id}/brand-profile"
        )
        invalid = client.put(
            profile_path,
            json={"brand_name": "X", "positioning": "short", "voice": "x"},
            headers=owner_headers,
        )
        assert invalid.status_code == 422

        other_headers = provision_test_user(client, "brand-outsider@example.test")
        denied_get = client.get(profile_path, headers=other_headers)
        denied_put = client.put(
            profile_path,
            json={
                "brand_name": "Signalboard",
                "positioning": "Privacy-first product analytics for growing software teams.",
                "voice": "Clear, practical, and evidence-led.",
            },
            headers=other_headers,
        )
        assert denied_get.status_code == 403
        assert denied_put.status_code == 403
