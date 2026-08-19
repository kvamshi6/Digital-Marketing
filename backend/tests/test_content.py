import asyncio
from dataclasses import dataclass
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.main import create_app
from app.models.core import (
    BrandProfile,
    ContentBrief,
    ContentDraft,
    ContentRequest,
    Product,
    StrategyBrief,
    TaskJob,
)
from app.schemas.content import (
    ContentBriefContent,
    ContentDraftContent,
    ContentDraftMetadata,
    ContentDraftSection,
    ContentOutlineSection,
)
from app.schemas.seo import SeoStrategyContent
from app.schemas.workspaces import StrategyBriefContent
from app.services.content import ContentGenerationContext
from tests.auth_helpers import (
    TEST_AUTH_SECRET,
    provision_test_user,
    provision_workspace_member,
)


class TestStrategyProvider:
    name = "content-strategy-test-double"

    async def generate(
        self, product: Product, brand_profile: BrandProfile | None
    ) -> StrategyBriefContent:
        brand = brand_profile.brand_name if brand_profile else product.name
        return StrategyBriefContent(
            executive_summary=f"Approved strategy for {brand}: {product.description}",
            primary_audience=product.target_audience or "Product teams",
            positioning=(brand_profile.positioning if brand_profile else product.description),
            recommended_channels=["SEO"],
            message_pillars=["Useful guidance"],
            execution_notes="Keep all claims limited to the supplied product information.",
        )


class TestSeoProvider:
    name = "content-seo-test-double"

    async def generate(
        self,
        product: Product,
        brand_profile: BrandProfile | None,
        marketing_brief: StrategyBrief,
    ) -> SeoStrategyContent:
        marker = product.description
        return SeoStrategyContent(
            seo_objective=f"Create useful topic coverage for {marker}.",
            search_positioning=f"Helpful search positioning for {marker}.",
            target_search_audiences=[product.target_audience or "Product teams"],
            seed_topics=[marker],
            keyword_themes=[f"{marker} guide"],
            search_intent_categories=["informational"],
            priority_opportunities=[f"Explain {marker} clearly"],
            recommended_page_types=["article"],
            content_opportunities=[f"A practical article about {marker}"],
            technical_considerations=["Use semantic headings."],
            on_page_recommendations=["Answer the reader's question directly."],
            internal_linking_direction="Link only to known relevant product pages when available.",
            measurement_recommendations=["Review qualified organic visits when measurement is configured."],
            assumptions=["No external search metrics were supplied."],
            risks=["Validate facts with a subject-matter reviewer."],
            next_actions=["Create a reviewable content brief."],
        )


class DeterministicContentProvider:
    """A test-only provider that captures exactly which product-scoped context it received."""

    name = "content-test-double"

    def __init__(self) -> None:
        self.contexts: list[ContentGenerationContext] = []

    async def generate_brief(self, context: ContentGenerationContext) -> ContentBriefContent:
        self.contexts.append(context)
        brand = context.brand_profile.brand_name if context.brand_profile else context.product.name
        return ContentBriefContent(
            working_title=f"A practical guide to {context.request.topic}",
            content_objective=context.request.objective,
            target_audience=context.request.target_audience or context.product.target_audience or "Readers",
            primary_topic=context.request.topic,
            seo_search_intent=context.request.search_intent,
            keyword_themes=[
                context.request.target_keyword or context.seo_strategy.content["keyword_themes"][0]
            ],
            recommended_angle=f"Help readers evaluate {context.request.topic} with {brand} guidance.",
            key_messages=[context.product.description, context.marketing_brief.content["positioning"]],
            outline=[
                ContentOutlineSection(
                    heading="Start with the reader problem",
                    purpose="Frame the practical question before introducing product context.",
                )
            ],
            brand_guidance=context.brand_profile.voice if context.brand_profile else None,
            call_to_action=context.request.desired_call_to_action,
            seo_considerations=context.seo_strategy.content["on_page_recommendations"],
            internal_link_opportunities=[context.seo_strategy.content["internal_linking_direction"]],
            assumptions=["Only persisted product and approved strategy data were supplied."],
            factual_gaps=["No external studies, statistics, testimonials, or pricing evidence was supplied."],
        )

    async def generate_draft(
        self, context: ContentGenerationContext, brief: ContentBriefContent
    ) -> ContentDraftContent:
        cta = context.request.desired_call_to_action or "review the next step"
        body = (
            f"This guide helps readers think through {context.request.topic} using the supplied product "
            f"context. It explains the reader problem, offers a practical way to evaluate options, and "
            f"keeps claims limited to the information available for {context.product.name}."
        )
        return ContentDraftContent(
            title=brief.working_title,
            summary=f"A practical, evidence-limited introduction to {context.request.topic} for review.",
            body=body,
            sections=[
                ContentDraftSection(
                    heading="Start with the reader problem",
                    content=(
                        f"Readers can use this section to consider {context.request.topic} before they "
                        "make a decision or request additional product information."
                    ),
                )
            ],
            call_to_action=cta,
            metadata=ContentDraftMetadata(
                meta_title=brief.working_title[:120],
                meta_description=f"A reviewable guide to {context.request.topic} based on approved context.",
                suggested_slug="reviewable-content-guide",
            ),
        )


class InvalidContentProvider(DeterministicContentProvider):
    async def generate_brief(self, context: ContentGenerationContext) -> ContentBriefContent:
        return {"working_title": "x"}  # type: ignore[return-value]


class UnsafeContentProvider(DeterministicContentProvider):
    async def generate_draft(
        self, context: ContentGenerationContext, brief: ContentBriefContent
    ) -> ContentDraftContent:
        draft = await super().generate_draft(context, brief)
        return draft.model_copy(update={"body": f"{draft.body} It improves results by 95%."})


@dataclass(frozen=True)
class UpstreamArtifacts:
    product_id: str
    strategy_id: str
    seo_id: str


def _create_product_and_approved_upstream(
    client: TestClient,
    workspace_id: str,
    owner_headers: dict[str, str],
    reviewer_headers: dict[str, str],
    *,
    name: str,
    description: str,
    audience: str,
    brand_name: str,
) -> UpstreamArtifacts:
    product = client.post(
        f"/api/v1/workspaces/{workspace_id}/products",
        json={"name": name, "description": description, "target_audience": audience},
        headers=owner_headers,
    )
    assert product.status_code == 201
    product_id = product.json()["id"]
    profile = client.put(
        f"/api/v1/workspaces/{workspace_id}/products/{product_id}/brand-profile",
        json={
            "brand_name": brand_name,
            "positioning": f"Useful, practical positioning for {description}.",
            "voice": f"Clear and careful for {description}.",
        },
        headers=owner_headers,
    )
    assert profile.status_code == 200
    strategy = client.post(
        f"/api/v1/workspaces/{workspace_id}/products/{product_id}/strategy-briefs",
        headers=owner_headers,
    )
    assert strategy.status_code == 201
    strategy_approval = client.post(
        f"/api/v1/workspaces/{workspace_id}/strategy-briefs/{strategy.json()['id']}/approval-requests",
        headers=owner_headers,
    )
    assert strategy_approval.status_code == 201
    assert client.post(
        f"/api/v1/workspaces/{workspace_id}/strategy-briefs/{strategy.json()['id']}"
        f"/approval-requests/{strategy_approval.json()['id']}/decision",
        json={"decision": "approved"},
        headers=reviewer_headers,
    ).status_code == 200
    seo = client.post(
        f"/api/v1/workspaces/{workspace_id}/products/{product_id}/seo-strategies",
        headers=owner_headers,
    )
    assert seo.status_code == 201
    seo_approval = client.post(
        f"/api/v1/workspaces/{workspace_id}/seo-strategies/{seo.json()['id']}/approval-requests",
        headers=owner_headers,
    )
    assert seo_approval.status_code == 201
    assert client.post(
        f"/api/v1/workspaces/{workspace_id}/seo-strategies/{seo.json()['id']}"
        f"/approval-requests/{seo_approval.json()['id']}/decision",
        json={"decision": "approved"},
        headers=reviewer_headers,
    ).status_code == 200
    return UpstreamArtifacts(product_id, strategy.json()["id"], seo.json()["id"])


def _content_request_payload(topic: str) -> dict[str, str]:
    return {
        "content_type": "article",
        "objective": "Help a qualified reader understand a practical evaluation approach.",
        "topic": topic,
        "target_audience": "A specific qualified reader group",
        "target_keyword": f"{topic} guide",
        "search_intent": "informational",
        "desired_call_to_action": "Request a product walkthrough",
        "instructions": "Keep the content factual and suitable for internal review.",
    }


def test_authenticated_content_agent_e2e_persists_reviewable_artifacts(tmp_path: Path) -> None:
    database_url = f"sqlite+aiosqlite:///{tmp_path / 'content-e2e.db'}"
    provider = DeterministicContentProvider()
    app = create_app(
        database_url=database_url,
        initialize_schema_for_tests=True,
        strategy_provider=TestStrategyProvider(),
        seo_strategy_provider=TestSeoProvider(),
        content_provider=provider,
        auth_secret=TEST_AUTH_SECRET,
    )
    with TestClient(app) as client:
        owner_headers = provision_test_user(client, "content-owner@example.test")
        workspace = client.post(
            "/api/v1/workspaces", json={"name": "Content E2E workspace"}, headers=owner_headers
        )
        assert workspace.status_code == 201
        workspace_id = workspace.json()["id"]
        reviewer_headers = provision_workspace_member(
            client, "content-reviewer@example.test", workspace_id, "admin"
        )
        upstream = _create_product_and_approved_upstream(
            client,
            workspace_id,
            owner_headers,
            reviewer_headers,
            name="Workflow Atlas",
            description="workflow-atlas-product-marker",
            audience="Operations leaders at growing B2B software companies",
            brand_name="Workflow Atlas",
        )
        path = f"/api/v1/workspaces/{workspace_id}/products/{upstream.product_id}/content-requests"
        assert client.post(path, json=_content_request_payload("workflow planning")).status_code == 401
        generated = client.post(
            path,
            json=_content_request_payload("workflow planning"),
            headers={**owner_headers, "X-Request-ID": "content-generate"},
        )
        assert generated.status_code == 201
        result = generated.json()
        assert result["request"]["status"] == "review"
        assert result["brief"]["content"]["primary_topic"] == "workflow planning"
        assert result["draft"]["status"] == "draft"
        assert result["draft"]["source_strategy_brief_id"] == upstream.strategy_id
        assert result["draft"]["source_seo_strategy_id"] == upstream.seo_id
        assert result["draft"]["metadata_json"]["suggested_slug"] == "reviewable-content-guide"
        assert provider.contexts[0].brand_profile is not None
        assert provider.contexts[0].brand_profile.brand_name == "Workflow Atlas"
        assert provider.contexts[0].marketing_brief.id == upstream.strategy_id
        assert provider.contexts[0].seo_strategy.id == upstream.seo_id

        drafts_path = f"/api/v1/workspaces/{workspace_id}/products/{upstream.product_id}/content-drafts"
        listed_drafts = client.get(drafts_path, headers=owner_headers)
        assert listed_drafts.status_code == 200
        assert [draft["id"] for draft in listed_drafts.json()] == [result["draft"]["id"]]
        assert client.get(
            f"/api/v1/workspaces/{workspace_id}/products/{upstream.product_id}/content-briefs",
            headers=owner_headers,
        ).json()[0]["id"] == result["brief"]["id"]

        tasks = client.get(f"/api/v1/workspaces/{workspace_id}/tasks", headers=owner_headers)
        content_task = next(task for task in tasks.json() if task["task_type"] == "content.generate")
        assert content_task["status"] == "completed"
        assert set(content_task) == {
            "id", "workspace_id", "task_type", "status", "error_code", "created_at", "started_at", "completed_at"
        }
        assert "input_payload" not in content_task and "output_payload" not in content_task

        async def persisted_records() -> tuple[ContentRequest, ContentBrief, ContentDraft, TaskJob]:
            async with app.state.database.session_factory() as session:
                request = await session.get(ContentRequest, result["request"]["id"])
                brief = await session.get(ContentBrief, result["brief"]["id"])
                draft = await session.get(ContentDraft, result["draft"]["id"])
                task = await session.get(TaskJob, content_task["id"])
                assert request is not None and brief is not None and draft is not None and task is not None
                return request, brief, draft, task

        request, brief, draft, task = asyncio.run(persisted_records())
        assert request.source_strategy_brief_id == upstream.strategy_id
        assert request.source_seo_strategy_id == upstream.seo_id
        assert request.status == "review"
        assert brief.source_task_id == task.id
        assert draft.content_brief_id == brief.id
        assert draft.title == result["draft"]["title"]
        assert task.input_payload == {
            "product_id": upstream.product_id,
            "content_request_id": request.id,
            "marketing_brief_id": upstream.strategy_id,
            "seo_strategy_id": upstream.seo_id,
        }
        assert task.output_payload == {"content_brief_id": brief.id, "content_draft_id": draft.id}

        approval_path = f"{drafts_path}/{draft.id}/approval-requests"
        approval = client.post(
            approval_path, headers={**owner_headers, "X-Request-ID": "content-approval-request"}
        )
        assert approval.status_code == 201
        decision_path = f"{approval_path}/{approval.json()['id']}/decision"
        assert client.post(
            decision_path, json={"decision": "approved"}, headers=owner_headers
        ).status_code == 403
        decision = client.post(
            decision_path,
            json={"decision": "approved", "note": "Approved for internal use only."},
            headers={**reviewer_headers, "X-Request-ID": "content-approval-decision"},
        )
        assert decision.status_code == 200
        assert decision.json()["status"] == "approved"
        assert client.post(
            decision_path, json={"decision": "rejected"}, headers=reviewer_headers
        ).status_code == 409
        assert client.get(f"{drafts_path}/{draft.id}", headers=owner_headers).json()["status"] == "approved"

        events = client.get(f"/api/v1/workspaces/{workspace_id}/audit-events", headers=owner_headers)
        actions = [event["action"] for event in events.json()]
        assert {
            "content.generation_requested",
            "content_brief.generated",
            "content_draft.generated",
            "content_artifact.persisted",
            "content.approval_requested",
            "content.approved",
        }.issubset(actions)
        assert all(event["actor_type"] == "user" and event["actor_id"] for event in events.json())
        content_events = [event for event in events.json() if event["action"].startswith("content")]
        assert all(event["request_id"] == "content-generate" for event in content_events[:4])
        assert content_events[-2]["request_id"] == "content-approval-request"
        assert content_events[-1]["request_id"] == "content-approval-decision"


def test_content_provider_failures_are_safe_and_observable(tmp_path: Path) -> None:
    database_url = f"sqlite+aiosqlite:///{tmp_path / 'content-failures.db'}"
    app = create_app(
        database_url=database_url,
        initialize_schema_for_tests=True,
        strategy_provider=TestStrategyProvider(),
        seo_strategy_provider=TestSeoProvider(),
        content_provider=InvalidContentProvider(),
        auth_secret=TEST_AUTH_SECRET,
    )
    with TestClient(app) as client:
        owner_headers = provision_test_user(client, "content-failure-owner@example.test")
        workspace = client.post(
            "/api/v1/workspaces", json={"name": "Content failures workspace"}, headers=owner_headers
        )
        workspace_id = workspace.json()["id"]
        reviewer_headers = provision_workspace_member(
            client, "content-failure-reviewer@example.test", workspace_id, "admin"
        )
        upstream = _create_product_and_approved_upstream(
            client,
            workspace_id,
            owner_headers,
            reviewer_headers,
            name="Failure Safe Product",
            description="failure-safe-marker",
            audience="Safe test readers",
            brand_name="Failure Safe",
        )
        path = f"/api/v1/workspaces/{workspace_id}/products/{upstream.product_id}/content-requests"
        invalid = client.post(path, json=_content_request_payload("safe content"), headers=owner_headers)
        assert invalid.status_code == 502
        assert invalid.json()["detail"] == "Content provider returned invalid output"
        task = next(
            task
            for task in client.get(f"/api/v1/workspaces/{workspace_id}/tasks", headers=owner_headers).json()
            if task["task_type"] == "content.generate"
        )
        assert task["status"] == "failed" and task["error_code"] == "invalid_provider_output"
        assert "input_payload" not in task and "output_payload" not in task

    unsafe_app = create_app(
        database_url=f"sqlite+aiosqlite:///{tmp_path / 'content-unsafe.db'}",
        initialize_schema_for_tests=True,
        strategy_provider=TestStrategyProvider(),
        seo_strategy_provider=TestSeoProvider(),
        content_provider=UnsafeContentProvider(),
        auth_secret=TEST_AUTH_SECRET,
    )
    with TestClient(unsafe_app) as client:
        owner_headers = provision_test_user(client, "content-unsafe-owner@example.test")
        workspace = client.post(
            "/api/v1/workspaces", json={"name": "Unsafe content workspace"}, headers=owner_headers
        )
        workspace_id = workspace.json()["id"]
        reviewer_headers = provision_workspace_member(
            client, "content-unsafe-reviewer@example.test", workspace_id, "admin"
        )
        upstream = _create_product_and_approved_upstream(
            client,
            workspace_id,
            owner_headers,
            reviewer_headers,
            name="Unsafe Product",
            description="unsafe-marker",
            audience="Safe test readers",
            brand_name="Unsafe Brand",
        )
        unsafe = client.post(
            f"/api/v1/workspaces/{workspace_id}/products/{upstream.product_id}/content-requests",
            json=_content_request_payload("safe content"),
            headers=owner_headers,
        )
        assert unsafe.status_code == 502
        assert unsafe.json()["detail"] == "Content provider returned unsafe output"
        unsafe_task = next(
            task
            for task in client.get(f"/api/v1/workspaces/{workspace_id}/tasks", headers=owner_headers).json()
            if task["task_type"] == "content.generate"
        )
        assert unsafe_task["error_code"] == "unsafe_provider_output"

    unavailable_app = create_app(
        database_url=f"sqlite+aiosqlite:///{tmp_path / 'content-unavailable.db'}",
        initialize_schema_for_tests=True,
        strategy_provider=TestStrategyProvider(),
        seo_strategy_provider=TestSeoProvider(),
        auth_secret=TEST_AUTH_SECRET,
    )
    with TestClient(unavailable_app) as client:
        owner_headers = provision_test_user(client, "content-unavailable-owner@example.test")
        workspace = client.post(
            "/api/v1/workspaces", json={"name": "Unavailable content workspace"}, headers=owner_headers
        )
        workspace_id = workspace.json()["id"]
        reviewer_headers = provision_workspace_member(
            client, "content-unavailable-reviewer@example.test", workspace_id, "admin"
        )
        upstream = _create_product_and_approved_upstream(
            client,
            workspace_id,
            owner_headers,
            reviewer_headers,
            name="Unavailable Product",
            description="unavailable-marker",
            audience="Safe test readers",
            brand_name="Unavailable Brand",
        )
        unavailable = client.post(
            f"/api/v1/workspaces/{workspace_id}/products/{upstream.product_id}/content-requests",
            json=_content_request_payload("safe content"),
            headers=owner_headers,
        )
        assert unavailable.status_code == 503
        task = next(
            task
            for task in client.get(f"/api/v1/workspaces/{workspace_id}/tasks", headers=owner_headers).json()
            if task["task_type"] == "content.generate"
        )
        assert task["error_code"] == "provider_unavailable"


def test_content_is_product_agnostic_and_workspace_isolated(tmp_path: Path) -> None:
    database_url = f"sqlite+aiosqlite:///{tmp_path / 'content-portability.db'}"
    provider = DeterministicContentProvider()
    app = create_app(
        database_url=database_url,
        initialize_schema_for_tests=True,
        strategy_provider=TestStrategyProvider(),
        seo_strategy_provider=TestSeoProvider(),
        content_provider=provider,
        auth_secret=TEST_AUTH_SECRET,
    )
    with TestClient(app) as client:
        owner_headers = provision_test_user(client, "content-portability-owner@example.test")
        workspace = client.post(
            "/api/v1/workspaces", json={"name": "Content portability workspace"}, headers=owner_headers
        )
        workspace_id = workspace.json()["id"]
        reviewer_headers = provision_workspace_member(
            client, "content-portability-reviewer@example.test", workspace_id, "admin"
        )
        product_a = _create_product_and_approved_upstream(
            client,
            workspace_id,
            owner_headers,
            reviewer_headers,
            name="B2B Ops System",
            description="b2b-operations-product-marker",
            audience="Operations leaders at B2B software companies",
            brand_name="B2B Ops Brand",
        )
        product_b = _create_product_and_approved_upstream(
            client,
            workspace_id,
            owner_headers,
            reviewer_headers,
            name="Consumer Garden Kit",
            description="consumer-garden-product-marker",
            audience="Home gardeners",
            brand_name="Consumer Garden Brand",
        )
        generated_a = client.post(
            f"/api/v1/workspaces/{workspace_id}/products/{product_a.product_id}/content-requests",
            json=_content_request_payload("operations workflow planning"),
            headers=owner_headers,
        )
        generated_b = client.post(
            f"/api/v1/workspaces/{workspace_id}/products/{product_b.product_id}/content-requests",
            json=_content_request_payload("seasonal garden planning"),
            headers=owner_headers,
        )
        assert generated_a.status_code == generated_b.status_code == 201
        result_a, result_b = generated_a.json(), generated_b.json()
        assert provider.contexts[0].product.id == product_a.product_id
        assert provider.contexts[0].seo_strategy.id == product_a.seo_id
        assert provider.contexts[0].brand_profile is not None
        assert provider.contexts[0].brand_profile.brand_name == "B2B Ops Brand"
        assert provider.contexts[1].product.id == product_b.product_id
        assert provider.contexts[1].seo_strategy.id == product_b.seo_id
        assert provider.contexts[1].brand_profile is not None
        assert provider.contexts[1].brand_profile.brand_name == "Consumer Garden Brand"
        assert "consumer-garden-product-marker" not in str(provider.contexts[0])
        assert "b2b-operations-product-marker" not in str(provider.contexts[1])
        assert product_a.seo_id != product_b.seo_id

        product_b_drafts = client.get(
            f"/api/v1/workspaces/{workspace_id}/products/{product_b.product_id}/content-drafts",
            headers=owner_headers,
        )
        assert [item["id"] for item in product_b_drafts.json()] == [result_b["draft"]["id"]]
        wrong_product = client.get(
            f"/api/v1/workspaces/{workspace_id}/products/{product_b.product_id}/content-drafts/"
            f"{result_a['draft']['id']}",
            headers=owner_headers,
        )
        assert wrong_product.status_code == 404

        outsider_headers = provision_test_user(client, "content-other-workspace@example.test")
        outsider_workspace = client.post(
            "/api/v1/workspaces", json={"name": "Separate content workspace"}, headers=outsider_headers
        )
        assert outsider_workspace.status_code == 201
        assert client.get(
            f"/api/v1/workspaces/{workspace_id}/products/{product_a.product_id}/content-drafts",
            headers=outsider_headers,
        ).status_code == 403
        assert client.post(
            f"/api/v1/workspaces/{workspace_id}/products/{product_a.product_id}/content-requests",
            json=_content_request_payload("blocked request"),
            headers=outsider_headers,
        ).status_code == 403
        assert client.post(
            f"/api/v1/workspaces/{workspace_id}/products/{product_a.product_id}/content-drafts/"
            f"{result_a['draft']['id']}/approval-requests",
            headers=outsider_headers,
        ).status_code == 403

        async def records() -> tuple[list[ContentDraft], list[ContentRequest]]:
            async with app.state.database.session_factory() as session:
                return (
                    list((await session.scalars(select(ContentDraft))).all()),
                    list((await session.scalars(select(ContentRequest))).all()),
                )

        drafts, requests = asyncio.run(records())
        assert {draft.product_id for draft in drafts} == {product_a.product_id, product_b.product_id}
        for draft, request in zip(sorted(drafts, key=lambda item: item.product_id), sorted(requests, key=lambda item: item.product_id), strict=True):
            assert draft.product_id == request.product_id
            assert draft.source_seo_strategy_id == request.source_seo_strategy_id
