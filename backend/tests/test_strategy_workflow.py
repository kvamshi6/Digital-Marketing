from pathlib import Path

from fastapi.testclient import TestClient

from app.main import create_app
from app.models.core import BrandProfile, Product
from app.schemas.workspaces import StrategyBriefContent
from tests.auth_helpers import (
    TEST_AUTH_SECRET,
    provision_test_user,
    provision_workspace_member,
)


class TestStrategyProvider:
    """A deterministic test double; it is never configured in the running application."""

    name = "test-double"

    async def generate(
        self, product: Product, brand_profile: BrandProfile | None
    ) -> StrategyBriefContent:
        return StrategyBriefContent(
            executive_summary=f"A focused growth strategy for {product.name}.",
            primary_audience="Product-led software teams",
            positioning="Privacy-respecting analytics for teams that value customer trust.",
            recommended_channels=["SEO", "Lifecycle email"],
            message_pillars=["Privacy", "Product insight"],
            execution_notes="Validate positioning with interviews before any channel activation.",
        )


def create_workspace_and_product(client: TestClient, headers: dict[str, str]) -> tuple[str, str]:
    workspace = client.post(
        "/api/v1/workspaces", json={"name": "Strategy workspace"}, headers=headers
    )
    workspace_id = workspace.json()["id"]
    product = client.post(
        f"/api/v1/workspaces/{workspace_id}/products",
        json={
            "name": "Analytics platform",
            "description": "A privacy-respecting product analytics platform.",
        }, headers=headers,
    )
    return workspace_id, product.json()["id"]


def test_strategy_generation_is_explicitly_unavailable_without_provider(tmp_path: Path) -> None:
    database_url = f"sqlite+aiosqlite:///{tmp_path / 'unavailable-provider.db'}"
    with TestClient(
        create_app(database_url=database_url, initialize_schema_for_tests=True, auth_secret=TEST_AUTH_SECRET)
    ) as client:
        headers = provision_test_user(client, "strategy@example.test")
        workspace_id, product_id = create_workspace_and_product(client, headers)
        response = client.post(
            f"/api/v1/workspaces/{workspace_id}/products/{product_id}/strategy-briefs", headers=headers
        )
        tasks = client.get(f"/api/v1/workspaces/{workspace_id}/tasks", headers=headers)

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Strategy generation is unavailable until a real approved provider is configured."
    )
    assert tasks.json()[0]["task_type"] == "strategy.generate"
    assert tasks.json()[0]["status"] == "failed"
    assert tasks.json()[0]["error_code"] == "provider_unavailable"


def test_test_double_supports_typed_brief_and_single_approval_decision(tmp_path: Path) -> None:
    database_url = f"sqlite+aiosqlite:///{tmp_path / 'strategy-workflow.db'}"
    with TestClient(
        create_app(
            database_url=database_url,
            initialize_schema_for_tests=True,
            strategy_provider=TestStrategyProvider(),
            auth_secret=TEST_AUTH_SECRET,
        )
    ) as client:
        headers = provision_test_user(client, "strategy@example.test")
        workspace_id, product_id = create_workspace_and_product(client, headers)
        brief = client.post(
            f"/api/v1/workspaces/{workspace_id}/products/{product_id}/strategy-briefs",
            headers={**headers, "X-Request-ID": "strategy-generate"},
        )
        assert brief.status_code == 201
        assert brief.json()["provider_name"] == "test-double"
        assert brief.json()["status"] == "draft"
        assert brief.json()["content"]["recommended_channels"] == ["SEO", "Lifecycle email"]
        tasks = client.get(f"/api/v1/workspaces/{workspace_id}/tasks", headers=headers)
        assert tasks.json()[0]["status"] == "completed"
        assert set(tasks.json()[0]) == {
            "id",
            "workspace_id",
            "task_type",
            "status",
            "error_code",
            "created_at",
            "started_at",
            "completed_at",
        }

        approval = client.post(
            f"/api/v1/workspaces/{workspace_id}/strategy-briefs/{brief.json()['id']}/approval-requests", headers=headers
        )
        assert approval.status_code == 201
        assert approval.json()["status"] == "pending"

        decision_url = (
            f"/api/v1/workspaces/{workspace_id}/strategy-briefs/{brief.json()['id']}"
            f"/approval-requests/{approval.json()['id']}/decision"
        )
        admin_headers = provision_workspace_member(
            client, "reviewer@example.test", workspace_id, "admin"
        )
        decision = client.post(
            decision_url,
            json={"decision": "approved", "note": "Ready for human review record."}, headers=admin_headers,
        )
        assert decision.status_code == 200
        assert decision.json()["status"] == "approved"

        second_decision = client.post(decision_url, json={"decision": "rejected"}, headers=admin_headers)
        assert second_decision.status_code == 409

        events = client.get(f"/api/v1/workspaces/{workspace_id}/audit-events", headers=headers)
        assert [event["action"] for event in events.json()] == [
            "workspace.created",
            "product.created",
            "task.created",
            "task.running",
            "strategy_brief.generated",
            "task.completed",
            "approval.requested",
            "approval.approved",
        ]
        assert events.json()[2]["request_id"] == "strategy-generate"


def test_member_cannot_decide_and_owner_cannot_self_decide(tmp_path: Path) -> None:
    database_url = f"sqlite+aiosqlite:///{tmp_path / 'approval-role-test.db'}"
    with TestClient(
        create_app(
            database_url=database_url,
            initialize_schema_for_tests=True,
            strategy_provider=TestStrategyProvider(),
            auth_secret=TEST_AUTH_SECRET,
        )
    ) as client:
        owner_headers = provision_test_user(client, "owner@example.test")
        workspace_id, product_id = create_workspace_and_product(client, owner_headers)
        brief = client.post(
            f"/api/v1/workspaces/{workspace_id}/products/{product_id}/strategy-briefs",
            headers=owner_headers,
        )
        approval = client.post(
            f"/api/v1/workspaces/{workspace_id}/strategy-briefs/{brief.json()['id']}/approval-requests",
            headers=owner_headers,
        )
        decision_url = (
            f"/api/v1/workspaces/{workspace_id}/strategy-briefs/{brief.json()['id']}"
            f"/approval-requests/{approval.json()['id']}/decision"
        )
        member_headers = provision_workspace_member(
            client, "member@example.test", workspace_id, "member"
        )
        assert client.post(decision_url, json={"decision": "approved"}, headers=member_headers).status_code == 403
        assert client.post(decision_url, json={"decision": "approved"}, headers=owner_headers).status_code == 403
