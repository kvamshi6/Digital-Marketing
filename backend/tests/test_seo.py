import asyncio
from dataclasses import dataclass
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.main import create_app
from app.models.core import BrandProfile, Product, SeoStrategy, StrategyBrief, TaskJob
from app.schemas.seo import SeoStrategyContent
from app.schemas.workspaces import StrategyBriefContent
from tests.auth_helpers import (
    TEST_AUTH_SECRET,
    provision_test_user,
    provision_workspace_member,
)


class TestStrategyProvider:
    name = "strategy-test-double"

    async def generate(
        self, product: Product, brand_profile: BrandProfile | None
    ) -> StrategyBriefContent:
        return StrategyBriefContent(
            executive_summary=f"A focused growth strategy for {product.name}.",
            primary_audience="Privacy-conscious product teams",
            positioning="Trustworthy analytics for growing software teams.",
            recommended_channels=["SEO", "Lifecycle email"],
            message_pillars=["Trust", "Useful insight"],
            execution_notes="Validate the strategy with interviews before channel activation.",
        )


class DeterministicSeoProvider:
    """Deterministic local double used to exercise the task-backed SEO agent."""

    name = "seo-test-double"

    def __init__(self) -> None:
        self.received_product: Product | None = None
        self.received_brand_profile: BrandProfile | None = None
        self.received_marketing_brief: StrategyBrief | None = None

    async def generate(
        self,
        product: Product,
        brand_profile: BrandProfile | None,
        marketing_brief: StrategyBrief,
    ) -> SeoStrategyContent:
        self.received_product = product
        self.received_brand_profile = brand_profile
        self.received_marketing_brief = marketing_brief
        return SeoStrategyContent(
            seo_objective="Build durable organic discovery around privacy-first product analytics.",
            search_positioning="Position the product for teams seeking privacy-respecting analytics.",
            target_search_audiences=["Product-led SaaS teams"],
            seed_topics=["privacy-first product analytics"],
            keyword_themes=["privacy analytics alternatives"],
            search_intent_categories=["commercial investigation"],
            priority_opportunities=["Explain privacy-respecting analytics evaluation criteria."],
            recommended_page_types=["Comparison guide"],
            content_opportunities=["A buyer guide for privacy-aware analytics teams."],
            technical_considerations=["Confirm canonical and indexability behavior before launch."],
            on_page_recommendations=["Use descriptive headings tied to a single search intent."],
            internal_linking_direction="Link evaluation guidance to relevant product and privacy pages.",
            measurement_recommendations=["Measure qualified organic conversions with approved analytics."],
            assumptions=["No verified search-demand dataset was supplied for this draft."],
            risks=["Search demand and competitive claims require later evidence gathering."],
            next_actions=["Have an authorized reviewer validate research assumptions."],
        )


class InvalidSeoProvider(DeterministicSeoProvider):
    name = "invalid-seo-test-double"

    async def generate(  # type: ignore[override]
        self,
        product: Product,
        brand_profile: BrandProfile | None,
        marketing_brief: StrategyBrief,
    ) -> object:
        await super().generate(product, brand_profile, marketing_brief)
        return {"seo_objective": "too short"}


@dataclass(frozen=True)
class ProductFixture:
    brand_name: str
    product_name: str
    description: str
    audience: str
    positioning: str
    marker: str


class ProductAgnosticStrategyProvider:
    """A test-only double whose output is derived from whichever product it receives."""

    name = "product-agnostic-strategy-test-double"

    async def generate(
        self, product: Product, brand_profile: BrandProfile | None
    ) -> StrategyBriefContent:
        assert brand_profile is not None
        return StrategyBriefContent(
            executive_summary=(
                f"Strategy marker {product.description} for {product.target_audience}: "
                f"{brand_profile.positioning}"
            ),
            primary_audience=product.target_audience or "Unspecified audience",
            positioning=brand_profile.positioning,
            recommended_channels=["SEO", "Lifecycle email"],
            message_pillars=[brand_profile.brand_name, product.name],
            execution_notes=f"Validate the {product.name} hypothesis marked {product.description}.",
        )


class ProductAgnosticSeoProvider:
    """A test-only SEO double that exposes received input markers in typed recommendations."""

    name = "product-agnostic-seo-test-double"

    def __init__(self) -> None:
        self.contexts: list[tuple[str, str, str, str]] = []

    async def generate(
        self,
        product: Product,
        brand_profile: BrandProfile | None,
        marketing_brief: StrategyBrief,
    ) -> SeoStrategyContent:
        assert brand_profile is not None
        self.contexts.append(
            (
                product.id,
                product.description,
                brand_profile.positioning,
                marketing_brief.id,
            )
        )
        marker = product.description
        return SeoStrategyContent(
            seo_objective=f"Develop organic discovery for {product.name}: {marker}",
            search_positioning=(
                f"Use {brand_profile.positioning} for {product.target_audience} ({marker})."
            ),
            target_search_audiences=[product.target_audience or "Unspecified audience"],
            seed_topics=[f"{product.name} {marker}"],
            keyword_themes=[f"{brand_profile.brand_name} {marker}"],
            search_intent_categories=["commercial investigation"],
            priority_opportunities=[f"Explain the needs represented by {marker}."],
            recommended_page_types=["Buyer guide"],
            content_opportunities=[f"Create an evidence-limited guide for {product.name}."],
            technical_considerations=["Confirm canonical and indexability behavior before launch."],
            on_page_recommendations=["Use descriptive headings tied to a single search intent."],
            internal_linking_direction="Link relevant evaluation guidance to product and trust pages.",
            measurement_recommendations=["Measure qualified organic conversions with approved analytics."],
            assumptions=["No verified external search-demand dataset was supplied."],
            risks=["Demand and competitive claims require separate evidence gathering."],
            next_actions=["Have an authorized reviewer validate the research assumptions."],
        )


def create_workspace_and_product(
    client: TestClient, headers: dict[str, str], workspace_name: str = "SEO workspace"
) -> tuple[str, str]:
    workspace = client.post(
        "/api/v1/workspaces", json={"name": workspace_name}, headers=headers
    )
    assert workspace.status_code == 201
    product = client.post(
        f"/api/v1/workspaces/{workspace.json()['id']}/products",
        json={
            "name": "Signalboard analytics",
            "description": "Privacy-respecting analytics for product-led software teams.",
            "target_audience": "Product-led software teams",
        },
        headers=headers,
    )
    assert product.status_code == 201
    return workspace.json()["id"], product.json()["id"]


def approve_marketing_brief(
    client: TestClient, workspace_id: str, product_id: str, owner_headers: dict[str, str]
) -> tuple[dict[str, object], dict[str, str]]:
    brief = client.post(
        f"/api/v1/workspaces/{workspace_id}/products/{product_id}/strategy-briefs",
        headers=owner_headers,
    )
    assert brief.status_code == 201
    approval = client.post(
        f"/api/v1/workspaces/{workspace_id}/strategy-briefs/{brief.json()['id']}/approval-requests",
        headers=owner_headers,
    )
    assert approval.status_code == 201
    reviewer_headers = provision_workspace_member(
        client, "seo-reviewer@example.test", workspace_id, "admin"
    )
    decision = client.post(
        f"/api/v1/workspaces/{workspace_id}/strategy-briefs/{brief.json()['id']}"
        f"/approval-requests/{approval.json()['id']}/decision",
        json={"decision": "approved", "note": "Marketing strategy review complete."},
        headers=reviewer_headers,
    )
    assert decision.status_code == 200
    return brief.json(), reviewer_headers


def test_seo_generation_requires_authenticated_member_product_and_approved_brief(
    tmp_path: Path,
) -> None:
    database_url = f"sqlite+aiosqlite:///{tmp_path / 'seo-requirements.db'}"
    with TestClient(
        create_app(
            database_url=database_url,
            initialize_schema_for_tests=True,
            auth_secret=TEST_AUTH_SECRET,
        )
    ) as client:
        owner_headers = provision_test_user(client, "seo-owner@example.test")
        workspace_id, product_id = create_workspace_and_product(client, owner_headers)
        endpoint = f"/api/v1/workspaces/{workspace_id}/products/{product_id}/seo-strategies"
        assert client.post(endpoint).status_code == 401
        assert client.post(endpoint, headers=owner_headers).status_code == 409
        outsider_headers = provision_test_user(client, "seo-outsider@example.test")
        assert client.post(endpoint, headers=outsider_headers).status_code == 403
        other_workspace_id, _ = create_workspace_and_product(
            client, outsider_headers, "Other SEO workspace"
        )
        assert client.get(
            f"/api/v1/workspaces/{other_workspace_id}/products/{product_id}/seo-strategies",
            headers=outsider_headers,
        ).status_code == 404


def test_authenticated_seo_agent_vertical_slice_persists_context_and_audit(tmp_path: Path) -> None:
    database_url = f"sqlite+aiosqlite:///{tmp_path / 'seo-vertical-slice.db'}"
    seo_provider = DeterministicSeoProvider()
    app = create_app(
        database_url=database_url,
        initialize_schema_for_tests=True,
        strategy_provider=TestStrategyProvider(),
        seo_strategy_provider=seo_provider,
        auth_secret=TEST_AUTH_SECRET,
    )
    with TestClient(app) as client:
        owner_headers = provision_test_user(client, "seo-owner@example.test")
        workspace_id, product_id = create_workspace_and_product(client, owner_headers)
        profile = client.put(
            f"/api/v1/workspaces/{workspace_id}/products/{product_id}/brand-profile",
            json={
                "brand_name": "Signalboard",
                "positioning": "Privacy-first product analytics for growing software teams.",
                "voice": "Clear, practical, and evidence-led.",
            },
            headers=owner_headers,
        )
        assert profile.status_code == 200
        brief, reviewer_headers = approve_marketing_brief(
            client, workspace_id, product_id, owner_headers
        )
        created = client.post(
            f"/api/v1/workspaces/{workspace_id}/products/{product_id}/seo-strategies",
            headers={**owner_headers, "X-Request-ID": "seo-generate"},
        )
        assert created.status_code == 201
        seo_strategy = created.json()
        assert seo_strategy["provider_name"] == "seo-test-double"
        assert seo_strategy["status"] == "draft"
        assert seo_strategy["content"]["keyword_themes"] == ["privacy analytics alternatives"]
        assert "input_snapshot" not in seo_strategy
        assert not {
            "search_volume", "rankings", "cpc", "traffic", "keyword_difficulty", "backlinks"
        }.intersection(seo_strategy["content"])
        assert seo_provider.received_product is not None
        assert seo_provider.received_product.id == product_id
        assert seo_provider.received_brand_profile is not None
        assert seo_provider.received_brand_profile.id == profile.json()["id"]
        assert seo_provider.received_marketing_brief is not None
        assert seo_provider.received_marketing_brief.id == brief["id"]
        assert seo_provider.received_marketing_brief.status == "approved"

        retrieved = client.get(
            f"/api/v1/workspaces/{workspace_id}/seo-strategies/{seo_strategy['id']}",
            headers=owner_headers,
        )
        listed = client.get(
            f"/api/v1/workspaces/{workspace_id}/products/{product_id}/seo-strategies",
            headers=owner_headers,
        )
        assert retrieved.status_code == 200
        assert listed.status_code == 200
        assert [item["id"] for item in listed.json()] == [seo_strategy["id"]]

        tasks = client.get(
            f"/api/v1/workspaces/{workspace_id}/tasks", headers=owner_headers
        )
        assert tasks.status_code == 200
        seo_task = next(task for task in tasks.json() if task["task_type"] == "seo.strategy.generate")
        assert seo_task["status"] == "completed"
        assert set(seo_task) == {
            "id", "workspace_id", "task_type", "status", "error_code", "created_at", "started_at", "completed_at"
        }

        async def persisted_records() -> tuple[SeoStrategy, TaskJob]:
            async with app.state.database.session_factory() as session:
                saved_strategy = await session.get(SeoStrategy, seo_strategy["id"])
                saved_task = await session.get(TaskJob, seo_task["id"])
                assert saved_strategy is not None
                assert saved_task is not None
                return saved_strategy, saved_task

        saved_strategy, saved_task = asyncio.run(persisted_records())
        assert saved_strategy.input_snapshot["product"]["name"] == "Signalboard analytics"
        assert saved_strategy.input_snapshot["brand_profile"] == {
            "brand_name": "Signalboard",
            "positioning": "Privacy-first product analytics for growing software teams.",
            "voice": "Clear, practical, and evidence-led.",
        }
        assert saved_strategy.input_snapshot["marketing_brief_id"] == brief["id"]
        assert saved_strategy.input_snapshot["marketing_brief"]["primary_audience"] == "Privacy-conscious product teams"
        assert saved_task.input_payload == {"product_id": product_id, "marketing_brief_id": brief["id"]}
        assert saved_task.output_payload == {"seo_strategy_id": seo_strategy["id"]}

        approval = client.post(
            f"/api/v1/workspaces/{workspace_id}/seo-strategies/{seo_strategy['id']}/approval-requests",
            headers={**owner_headers, "X-Request-ID": "seo-approval-request"},
        )
        assert approval.status_code == 201
        decision_url = (
            f"/api/v1/workspaces/{workspace_id}/seo-strategies/{seo_strategy['id']}"
            f"/approval-requests/{approval.json()['id']}/decision"
        )
        assert client.post(decision_url, json={"decision": "approved"}, headers=owner_headers).status_code == 403
        decision = client.post(
            decision_url,
            json={"decision": "approved", "note": "SEO plan accepted for future work."},
            headers={**reviewer_headers, "X-Request-ID": "seo-approval-decision"},
        )
        assert decision.status_code == 200
        assert decision.json()["status"] == "approved"
        assert decision.json()["decided_at"] is not None
        assert client.post(decision_url, json={"decision": "rejected"}, headers=reviewer_headers).status_code == 409
        outsider_headers = provision_test_user(client, "seo-outsider@example.test")
        assert client.get(
            f"/api/v1/workspaces/{workspace_id}/seo-strategies/{seo_strategy['id']}", headers=outsider_headers
        ).status_code == 403
        assert client.post(
            f"/api/v1/workspaces/{workspace_id}/seo-strategies/{seo_strategy['id']}/approval-requests", headers=outsider_headers
        ).status_code == 403

        events = client.get(f"/api/v1/workspaces/{workspace_id}/audit-events", headers=owner_headers)
        assert events.status_code == 200
        assert [event["action"] for event in events.json()] == [
            "workspace.created", "product.created", "brand_profile.created", "task.created", "task.running",
            "strategy_brief.generated", "task.completed", "approval.requested", "approval.approved",
            "task.created", "task.running", "seo_strategy.generated", "task.completed",
            "seo_strategy.approval_requested", "seo_strategy.approved",
        ]
        assert all(event["actor_type"] == "user" and event["actor_id"] for event in events.json())
        assert events.json()[11]["request_id"] == "seo-generate"
        assert events.json()[13]["request_id"] == "seo-approval-request"
        assert events.json()[14]["request_id"] == "seo-approval-decision"


def test_seo_provider_failures_create_observable_failed_tasks(tmp_path: Path) -> None:
    database_url = f"sqlite+aiosqlite:///{tmp_path / 'seo-provider-failures.db'}"
    app = create_app(
        database_url=database_url,
        initialize_schema_for_tests=True,
        strategy_provider=TestStrategyProvider(),
        seo_strategy_provider=InvalidSeoProvider(),
        auth_secret=TEST_AUTH_SECRET,
    )
    with TestClient(app) as client:
        owner_headers = provision_test_user(client, "seo-owner@example.test")
        workspace_id, product_id = create_workspace_and_product(client, owner_headers)
        approve_marketing_brief(client, workspace_id, product_id, owner_headers)
        invalid = client.post(
            f"/api/v1/workspaces/{workspace_id}/products/{product_id}/seo-strategies", headers=owner_headers
        )
        assert invalid.status_code == 502
        assert invalid.json()["detail"] == "SEO strategy provider returned invalid output"
        task = next(
            task for task in client.get(f"/api/v1/workspaces/{workspace_id}/tasks", headers=owner_headers).json()
            if task["task_type"] == "seo.strategy.generate"
        )
        assert task["status"] == "failed"
        assert task["error_code"] == "invalid_provider_output"
        assert "input_payload" not in task and "output_payload" not in task

    unavailable_app = create_app(
        database_url=f"sqlite+aiosqlite:///{tmp_path / 'seo-unavailable.db'}",
        initialize_schema_for_tests=True,
        strategy_provider=TestStrategyProvider(),
        auth_secret=TEST_AUTH_SECRET,
    )
    with TestClient(unavailable_app) as client:
        owner_headers = provision_test_user(client, "seo-unavailable@example.test")
        workspace_id, product_id = create_workspace_and_product(client, owner_headers)
        approve_marketing_brief(client, workspace_id, product_id, owner_headers)
        unavailable = client.post(
            f"/api/v1/workspaces/{workspace_id}/products/{product_id}/seo-strategies", headers=owner_headers
        )
        assert unavailable.status_code == 503
        task = next(
            task for task in client.get(f"/api/v1/workspaces/{workspace_id}/tasks", headers=owner_headers).json()
            if task["task_type"] == "seo.strategy.generate"
        )
        assert task["status"] == "failed"
        assert task["error_code"] == "provider_unavailable"


def test_seo_agent_is_product_agnostic_and_workspace_isolated(tmp_path: Path) -> None:
    """Four unrelated products prove that SEO behavior is data-driven, not product-specific."""

    fixtures = [
        ProductFixture(
            brand_name="OrbitLedger",
            product_name="Marine survey workflow software",
            description="orbit-marine-surveyor-marker",
            audience="Independent marine surveyors and small marine inspection firms",
            positioning="Simple operational and financial workflow automation for marine surveying.",
            marker="orbit-marine-surveyor-marker",
        ),
        ProductFixture(
            brand_name="PeakPaws",
            product_name="Premium dog food",
            description="peak-dog-nutrition-marker",
            audience="Health-conscious dog owners",
            positioning="High-quality dog nutrition with transparent ingredients.",
            marker="peak-dog-nutrition-marker",
        ),
        ProductFixture(
            brand_name="NovaDental",
            product_name="Local dental clinic",
            description="nova-dental-care-marker",
            audience="Families and working professionals seeking dental care",
            positioning="Modern, convenient, trustworthy local dental care.",
            marker="nova-dental-care-marker",
        ),
        ProductFixture(
            brand_name="LumenKite",
            product_name="Community solar planning toolkit",
            description="lumen-community-solar-marker",
            audience="Community energy coordinators and local project teams",
            positioning="Practical planning support for community-scale solar projects.",
            marker="lumen-community-solar-marker",
        ),
    ]
    database_url = f"sqlite+aiosqlite:///{tmp_path / 'seo-portability.db'}"
    seo_provider = ProductAgnosticSeoProvider()
    app = create_app(
        database_url=database_url,
        initialize_schema_for_tests=True,
        strategy_provider=ProductAgnosticStrategyProvider(),
        seo_strategy_provider=seo_provider,
        auth_secret=TEST_AUTH_SECRET,
    )
    with TestClient(app) as client:
        owner_headers = provision_test_user(client, "portability-owner@example.test")
        workspace = client.post(
            "/api/v1/workspaces",
            json={"name": "Multi-product SEO workspace"},
            headers=owner_headers,
        )
        assert workspace.status_code == 201
        workspace_id = workspace.json()["id"]
        reviewer_headers = provision_workspace_member(
            client, "portability-reviewer@example.test", workspace_id, "admin"
        )

        results: list[dict[str, object]] = []
        for index, fixture in enumerate(fixtures):
            product = client.post(
                f"/api/v1/workspaces/{workspace_id}/products",
                json={
                    "name": fixture.product_name,
                    "description": fixture.description,
                    "target_audience": fixture.audience,
                },
                headers=owner_headers,
            )
            assert product.status_code == 201
            product_id = product.json()["id"]
            profile = client.put(
                f"/api/v1/workspaces/{workspace_id}/products/{product_id}/brand-profile",
                json={
                    "brand_name": fixture.brand_name,
                    "positioning": fixture.positioning,
                    "voice": f"Clear, evidence-led, {fixture.marker}.",
                },
                headers=owner_headers,
            )
            assert profile.status_code == 200
            brief = client.post(
                f"/api/v1/workspaces/{workspace_id}/products/{product_id}/strategy-briefs",
                headers=owner_headers,
            )
            assert brief.status_code == 201
            marketing_approval = client.post(
                f"/api/v1/workspaces/{workspace_id}/strategy-briefs/{brief.json()['id']}"
                "/approval-requests",
                headers=owner_headers,
            )
            assert marketing_approval.status_code == 201
            assert client.post(
                f"/api/v1/workspaces/{workspace_id}/strategy-briefs/{brief.json()['id']}"
                f"/approval-requests/{marketing_approval.json()['id']}/decision",
                json={"decision": "approved"},
                headers=reviewer_headers,
            ).status_code == 200

            seo_strategy = client.post(
                f"/api/v1/workspaces/{workspace_id}/products/{product_id}/seo-strategies",
                headers={**owner_headers, "X-Request-ID": f"seo-portability-{index}"},
            )
            assert seo_strategy.status_code == 201
            strategy_data = seo_strategy.json()
            assert fixture.marker in strategy_data["content"]["seo_objective"]
            assert fixture.marker in strategy_data["content"]["search_positioning"]
            assert strategy_data["product_id"] == product_id
            assert strategy_data["source_strategy_brief_id"] == brief.json()["id"]
            assert not {
                "search_volume",
                "keyword_difficulty",
                "cpc",
                "rank_position",
                "traffic",
                "clicks",
                "impressions",
                "backlinks",
                "serp_measurements",
            }.intersection(strategy_data["content"])

            listed = client.get(
                f"/api/v1/workspaces/{workspace_id}/products/{product_id}/seo-strategies",
                headers=owner_headers,
            )
            assert listed.status_code == 200
            assert [item["id"] for item in listed.json()] == [strategy_data["id"]]
            assert client.get(
                f"/api/v1/workspaces/{workspace_id}/seo-strategies/{strategy_data['id']}",
                headers=owner_headers,
            ).json()["product_id"] == product_id

            seo_approval = client.post(
                f"/api/v1/workspaces/{workspace_id}/seo-strategies/{strategy_data['id']}"
                "/approval-requests",
                headers=owner_headers,
            )
            assert seo_approval.status_code == 201
            decision = "rejected" if fixture.brand_name == "LumenKite" else "approved"
            seo_decision = client.post(
                f"/api/v1/workspaces/{workspace_id}/seo-strategies/{strategy_data['id']}"
                f"/approval-requests/{seo_approval.json()['id']}/decision",
                json={"decision": decision},
                headers=reviewer_headers,
            )
            assert seo_decision.status_code == 200
            assert seo_decision.json()["status"] == decision
            results.append(
                {
                    "fixture": fixture,
                    "product_id": product_id,
                    "brief_id": brief.json()["id"],
                    "strategy_id": strategy_data["id"],
                    "task_id": strategy_data["source_task_id"],
                    "approval_id": seo_approval.json()["id"],
                    "decision": decision,
                }
            )

        tasks = client.get(
            f"/api/v1/workspaces/{workspace_id}/tasks", headers=owner_headers
        )
        assert tasks.status_code == 200
        seo_tasks = [task for task in tasks.json() if task["task_type"] == "seo.strategy.generate"]
        assert len(seo_tasks) == len(fixtures)
        assert all(task["status"] == "completed" for task in seo_tasks)
        safe_task_fields = {
            "id",
            "workspace_id",
            "task_type",
            "status",
            "error_code",
            "created_at",
            "started_at",
            "completed_at",
        }
        assert all(set(task) == safe_task_fields for task in seo_tasks)

        other_owner_headers = provision_test_user(client, "other-workspace@example.test")
        other_workspace = client.post(
            "/api/v1/workspaces",
            json={"name": "Separate SEO workspace"},
            headers=other_owner_headers,
        )
        assert other_workspace.status_code == 201
        first = results[0]
        first_fixture = first["fixture"]
        assert isinstance(first_fixture, ProductFixture)
        assert client.get(
            f"/api/v1/workspaces/{workspace_id}/seo-strategies/{first['strategy_id']}",
            headers=other_owner_headers,
        ).status_code == 403
        assert client.post(
            f"/api/v1/workspaces/{workspace_id}/products/{first['product_id']}/seo-strategies",
            headers=other_owner_headers,
        ).status_code == 403
        assert client.post(
            f"/api/v1/workspaces/{workspace_id}/seo-strategies/{first['strategy_id']}"
            "/approval-requests",
            headers=other_owner_headers,
        ).status_code == 403
        assert client.get(
            f"/api/v1/workspaces/{workspace_id}/tasks", headers=other_owner_headers
        ).status_code == 403
        assert client.get(
            f"/api/v1/workspaces/{workspace_id}/products/not-a-product/seo-strategies",
            headers=owner_headers,
        ).status_code == 404

        async def persisted_records() -> tuple[list[SeoStrategy], list[TaskJob], list[StrategyBrief]]:
            async with app.state.database.session_factory() as session:
                strategies = list((await session.scalars(select(SeoStrategy))).all())
                task_records = list((await session.scalars(select(TaskJob))).all())
                briefs = list((await session.scalars(select(StrategyBrief))).all())
                return strategies, task_records, briefs

        strategies, task_records, briefs = asyncio.run(persisted_records())
        assert len(strategies) == len(fixtures)
        assert len(briefs) == len(fixtures)
        for result in results:
            fixture = result["fixture"]
            assert isinstance(fixture, ProductFixture)
            strategy = next(item for item in strategies if item.id == result["strategy_id"])
            task = next(item for item in task_records if item.id == result["task_id"])
            assert strategy.workspace_id == workspace_id
            assert strategy.product_id == result["product_id"]
            assert strategy.source_strategy_brief_id == result["brief_id"]
            assert strategy.status == result["decision"]
            assert task.workspace_id == workspace_id
            assert task.input_payload == {
                "product_id": result["product_id"],
                "marketing_brief_id": result["brief_id"],
            }
            snapshot = strategy.input_snapshot
            assert snapshot["product"]["description"] == fixture.description
            assert snapshot["product"]["target_audience"] == fixture.audience
            assert snapshot["brand_profile"]["brand_name"] == fixture.brand_name
            assert snapshot["brand_profile"]["positioning"] == fixture.positioning
            assert snapshot["marketing_brief_id"] == result["brief_id"]
            assert fixture.marker in snapshot["marketing_brief"]["executive_summary"]
            for other_fixture in fixtures:
                if other_fixture != fixture:
                    assert other_fixture.marker not in str(snapshot)

        assert {(product_id, brief_id) for product_id, _, _, brief_id in seo_provider.contexts} == {
            (str(result["product_id"]), str(result["brief_id"])) for result in results
        }
        events = client.get(
            f"/api/v1/workspaces/{workspace_id}/audit-events", headers=owner_headers
        )
        assert events.status_code == 200
        generated_events = [event for event in events.json() if event["action"] == "seo_strategy.generated"]
        assert len(generated_events) == len(fixtures)
        assert {event["metadata_json"]["product_id"] for event in generated_events} == {
            result["product_id"] for result in results
        }
        seo_review_events = [
            event
            for event in events.json()
            if event["action"] in {
                "seo_strategy.approval_requested",
                "seo_strategy.approved",
                "seo_strategy.rejected",
            }
        ]
        assert len(seo_review_events) == len(fixtures) * 2
        assert {event["metadata_json"]["seo_strategy_id"] for event in seo_review_events} == {
            result["strategy_id"] for result in results
        }
        assert sum(event["action"] == "seo_strategy.rejected" for event in seo_review_events) == 1
        assert all(event["actor_type"] == "user" and event["actor_id"] for event in events.json())
