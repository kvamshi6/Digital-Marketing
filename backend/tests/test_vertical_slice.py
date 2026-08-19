import asyncio
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import create_app
from app.models.core import BrandProfile, Product, StrategyBrief, TaskJob
from app.schemas.workspaces import StrategyBriefContent
from tests.auth_helpers import (
    TEST_AUTH_SECRET,
    provision_test_user,
    provision_workspace_member,
)


class BrandAwareTestStrategyProvider:
    """A deterministic test double that is never configured in the running application."""

    name = "brand-aware-test-double"

    def __init__(self) -> None:
        self.received_brand_profile: BrandProfile | None = None

    async def generate(
        self, product: Product, brand_profile: BrandProfile | None
    ) -> StrategyBriefContent:
        self.received_brand_profile = brand_profile
        brand_name = brand_profile.brand_name if brand_profile else product.name
        return StrategyBriefContent(
            executive_summary=f"A focused growth strategy for {brand_name}.",
            primary_audience="Privacy-conscious product teams",
            positioning="A trustworthy analytics platform for growing software teams.",
            recommended_channels=["SEO", "Lifecycle email"],
            message_pillars=["Trust", "Useful insight"],
            execution_notes="Validate the strategy with interviews before any channel activation.",
        )


def test_authenticated_brand_to_strategy_approval_vertical_slice(tmp_path: Path) -> None:
    database_url = f"sqlite+aiosqlite:///{tmp_path / 'vertical-slice.db'}"
    provider = BrandAwareTestStrategyProvider()
    app = create_app(
        database_url=database_url,
        initialize_schema_for_tests=True,
        strategy_provider=provider,
        auth_secret=TEST_AUTH_SECRET,
    )
    with TestClient(app) as client:
        owner_headers = provision_test_user(client, "owner@example.test")
        workspace = client.post(
            "/api/v1/workspaces",
            json={"name": "Vertical slice workspace"},
            headers=owner_headers,
        )
        assert workspace.status_code == 201
        workspace_id = workspace.json()["id"]
        product = client.post(
            f"/api/v1/workspaces/{workspace_id}/products",
            json={
                "name": "Signalboard analytics",
                "description": "Privacy-respecting analytics for product-led software teams.",
                "target_audience": "Product-led software teams",
            },
            headers=owner_headers,
        )
        assert product.status_code == 201
        product_id = product.json()["id"]
        profile_path = (
            f"/api/v1/workspaces/{workspace_id}/products/{product_id}/brand-profile"
        )
        profile = client.put(
            profile_path,
            json={
                "brand_name": "Signalboard",
                "positioning": "Privacy-first product analytics for growing software teams.",
                "voice": "Clear, practical, and evidence-led.",
            },
            headers={**owner_headers, "X-Request-ID": "vertical-brand"},
        )
        assert profile.status_code == 200

        unauthenticated = client.post(
            f"/api/v1/workspaces/{workspace_id}/products/{product_id}/strategy-briefs"
        )
        assert unauthenticated.status_code == 401
        outsider_headers = provision_test_user(client, "outsider@example.test")
        cross_workspace = client.post(
            f"/api/v1/workspaces/{workspace_id}/products/{product_id}/strategy-briefs",
            headers=outsider_headers,
        )
        assert cross_workspace.status_code == 403
        assert client.get(
            f"/api/v1/workspaces/{workspace_id}/tasks", headers=owner_headers
        ).json() == []

        brief = client.post(
            f"/api/v1/workspaces/{workspace_id}/products/{product_id}/strategy-briefs",
            headers={**owner_headers, "X-Request-ID": "vertical-strategy"},
        )
        assert brief.status_code == 201
        brief_id = brief.json()["id"]
        assert brief.json()["provider_name"] == "brand-aware-test-double"
        assert provider.received_brand_profile is not None
        assert provider.received_brand_profile.id == profile.json()["id"]

        tasks = client.get(
            f"/api/v1/workspaces/{workspace_id}/tasks", headers=owner_headers
        )
        assert tasks.status_code == 200
        assert len(tasks.json()) == 1
        assert tasks.json()[0]["status"] == "completed"
        assert "input_payload" not in tasks.json()[0]
        assert "output_payload" not in tasks.json()[0]

        async def persisted_records() -> tuple[StrategyBrief, TaskJob]:
            async with app.state.database.session_factory() as session:
                saved_brief = await session.get(StrategyBrief, brief_id)
                saved_task = await session.get(TaskJob, tasks.json()[0]["id"])
                assert saved_brief is not None
                assert saved_task is not None
                return saved_brief, saved_task

        saved_brief, saved_task = asyncio.run(persisted_records())
        assert saved_brief.input_snapshot["brand_profile"] == {
            "brand_name": "Signalboard",
            "positioning": "Privacy-first product analytics for growing software teams.",
            "voice": "Clear, practical, and evidence-led.",
        }
        assert saved_task.input_payload == {
            "product_id": product_id,
            "brand_profile_id": profile.json()["id"],
        }
        assert saved_task.output_payload == {"strategy_brief_id": brief_id}

        approval = client.post(
            f"/api/v1/workspaces/{workspace_id}/strategy-briefs/{brief_id}/approval-requests",
            headers={**owner_headers, "X-Request-ID": "vertical-approval-request"},
        )
        assert approval.status_code == 201
        reviewer_headers = provision_workspace_member(
            client, "reviewer@example.test", workspace_id, "admin"
        )
        decision = client.post(
            f"/api/v1/workspaces/{workspace_id}/strategy-briefs/{brief_id}/approval-requests/"
            f"{approval.json()['id']}/decision",
            json={"decision": "approved", "note": "Review complete."},
            headers={**reviewer_headers, "X-Request-ID": "vertical-approval-decision"},
        )
        assert decision.status_code == 200
        assert decision.json()["status"] == "approved"

        events = client.get(
            f"/api/v1/workspaces/{workspace_id}/audit-events", headers=owner_headers
        )
        assert events.status_code == 200
        assert [event["action"] for event in events.json()] == [
            "workspace.created",
            "product.created",
            "brand_profile.created",
            "task.created",
            "task.running",
            "strategy_brief.generated",
            "task.completed",
            "approval.requested",
            "approval.approved",
        ]
        assert all(event["actor_type"] == "user" for event in events.json())
        assert all(event["actor_id"] is not None for event in events.json())
        assert events.json()[2]["request_id"] == "vertical-brand"
        assert events.json()[5]["request_id"] == "vertical-strategy"
        assert events.json()[7]["request_id"] == "vertical-approval-request"
        assert events.json()[8]["request_id"] == "vertical-approval-decision"
