import asyncio
from dataclasses import dataclass
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import select

from app.main import create_app
from app.models.core import (
    BrandProfile,
    Product,
    ResearchArtifact,
    ResearchClaim,
    ResearchClaimEvidence,
    ResearchRequest,
    ResearchSource,
    TaskJob,
)
from app.schemas.research import (
    ResearchArtifactContent,
    ResearchClaimContent,
    ResearchFindingContent,
    ResearchSourceContent,
)
from app.schemas.workspaces import StrategyBriefContent
from app.services.research import ResearchGenerationContext
from tests.auth_helpers import (
    TEST_AUTH_SECRET,
    provision_test_user,
    provision_workspace_member,
)


class TestStrategyProvider:
    name = "research-strategy-test-double"

    async def generate(
        self, product: Product, brand_profile: BrandProfile | None
    ) -> StrategyBriefContent:
        brand = brand_profile.brand_name if brand_profile else product.name
        return StrategyBriefContent(
            executive_summary=f"Approved strategy for {brand}: {product.description}",
            primary_audience=product.target_audience or "Product teams",
            positioning=brand_profile.positioning if brand_profile else product.description,
            recommended_channels=["Research"],
            message_pillars=["Careful analysis"],
            execution_notes="Keep claims tied to supplied context and labeled evidence.",
        )


class DeterministicResearchProvider:
    """Test-only provider that supplies no external sources or fabricated external facts."""

    name = "research-test-double"

    def __init__(self) -> None:
        self.contexts: list[ResearchGenerationContext] = []

    async def generate(self, context: ResearchGenerationContext) -> ResearchArtifactContent:
        self.contexts.append(context)
        product_marker = context.product.description
        return ResearchArtifactContent(
            executive_summary=(
                f"This {context.request.research_type} analysis is derived from the persisted product "
                f"context for {context.product.name}; external research was not supplied."
            ),
            findings=[
                ResearchFindingContent(
                    category=context.request.research_type,
                    heading="Persisted product context",
                    summary=f"The supplied product context identifies {product_marker} as the scope anchor.",
                    claim_keys=["product-context-claim"],
                )
            ],
            claims=[
                ResearchClaimContent(
                    claim_key="product-context-claim",
                    statement=(
                        f"The research scope is based on the persisted product description: "
                        f"{product_marker}."
                    ),
                    provenance_type="ai_inference",
                    confidence="low",
                    source_keys=["persisted-product-context"],
                    evidence_note="This is an AI-derived synthesis, not externally verified research.",
                )
            ],
            sources=[
                ResearchSourceContent(
                    source_key="persisted-product-context",
                    source_type="persisted_product_fact",
                    title="Persisted product profile",
                    evidence_notes="Workspace-scoped product and approved marketing context.",
                )
            ],
            opportunities=[f"Validate the highest-priority {context.request.research_type} hypothesis."],
            risks=["No external research provider or independently verified market evidence was supplied."],
            assumptions=["Persisted product context remains accurate."],
            unknowns=["External market, competitor, and audience evidence remains unverified."],
            research_gaps=["Use an approved read-only external research provider before treating claims as verified."],
            recommended_next_actions=["Review the evidence limitations before downstream use."],
        )


class InvalidResearchProvider(DeterministicResearchProvider):
    async def generate(self, context: ResearchGenerationContext) -> ResearchArtifactContent:
        return {"executive_summary": "too short"}  # type: ignore[return-value]


@dataclass(frozen=True)
class UpstreamProduct:
    product_id: str
    strategy_id: str


def _create_product_and_approved_strategy(
    client: TestClient,
    workspace_id: str,
    owner_headers: dict[str, str],
    reviewer_headers: dict[str, str],
    *,
    name: str,
    description: str,
    audience: str,
    brand_name: str,
) -> UpstreamProduct:
    product_response = client.post(
        f"/api/v1/workspaces/{workspace_id}/products",
        json={"name": name, "description": description, "target_audience": audience},
        headers=owner_headers,
    )
    assert product_response.status_code == 201
    product_id = product_response.json()["id"]
    profile_response = client.put(
        f"/api/v1/workspaces/{workspace_id}/products/{product_id}/brand-profile",
        json={
            "brand_name": brand_name,
            "positioning": f"Careful positioning for {description}.",
            "voice": f"Clear and evidence-aware for {description}.",
        },
        headers=owner_headers,
    )
    assert profile_response.status_code == 200
    strategy_response = client.post(
        f"/api/v1/workspaces/{workspace_id}/products/{product_id}/strategy-briefs",
        headers=owner_headers,
    )
    assert strategy_response.status_code == 201
    strategy_id = strategy_response.json()["id"]
    approval_response = client.post(
        f"/api/v1/workspaces/{workspace_id}/strategy-briefs/{strategy_id}/approval-requests",
        headers=owner_headers,
    )
    assert approval_response.status_code == 201
    assert client.post(
        f"/api/v1/workspaces/{workspace_id}/strategy-briefs/{strategy_id}/approval-requests/"
        f"{approval_response.json()['id']}/decision",
        json={"decision": "approved"},
        headers=reviewer_headers,
    ).status_code == 200
    return UpstreamProduct(product_id, strategy_id)


def _research_payload(research_type: str, objective: str) -> dict[str, object]:
    return {
        "research_type": research_type,
        "objective": objective,
        "questions": ["Which evidence should be gathered next?"],
        "scope": "A bounded initial research pass",
        "geography": "India",
        "competitor_targets": ["Named alternative only when supplied"],
        "audience_focus": "Decision-makers",
        "constraints": "Do not invent external facts or sources.",
        "user_context": "Use only authorized product context.",
    }


def test_research_artifact_requires_valid_external_source_provenance() -> None:
    with pytest.raises(ValidationError, match="External sources require a URL and retrieval timestamp"):
        ResearchArtifactContent(
            executive_summary="This output incorrectly attempts to represent an external source without metadata.",
            findings=[
                ResearchFindingContent(
                    category="market",
                    heading="Invalid evidence",
                    summary="The source contract must reject this before artifact persistence.",
                    claim_keys=["invalid-claim"],
                )
            ],
            claims=[
                ResearchClaimContent(
                    claim_key="invalid-claim",
                    statement="This cannot be accepted as externally verified without source metadata.",
                    provenance_type="external_source",
                    confidence="low",
                    source_keys=["missing-external-metadata"],
                )
            ],
            sources=[
                ResearchSourceContent(
                    source_key="missing-external-metadata",
                    source_type="external_source",
                    title="Missing required source information",
                )
            ],
        )


def test_authenticated_research_agent_e2e_persists_claims_sources_approval_and_audit(
    tmp_path: Path,
) -> None:
    provider = DeterministicResearchProvider()
    app = create_app(
        database_url=f"sqlite+aiosqlite:///{tmp_path / 'research-e2e.db'}",
        initialize_schema_for_tests=True,
        strategy_provider=TestStrategyProvider(),
        research_provider=provider,
        auth_secret=TEST_AUTH_SECRET,
    )
    with TestClient(app) as client:
        owner_headers = provision_test_user(client, "research-owner@example.test")
        workspace_response = client.post(
            "/api/v1/workspaces", json={"name": "Research E2E workspace"}, headers=owner_headers
        )
        assert workspace_response.status_code == 201
        workspace_id = workspace_response.json()["id"]
        reviewer_headers = provision_workspace_member(
            client, "research-reviewer@example.test", workspace_id, "admin"
        )
        upstream = _create_product_and_approved_strategy(
            client,
            workspace_id,
            owner_headers,
            reviewer_headers,
            name="Workflow Evidence",
            description="workflow-evidence-product-marker",
            audience="Operations leaders at growing software companies",
            brand_name="Workflow Evidence",
        )
        path = f"/api/v1/workspaces/{workspace_id}/products/{upstream.product_id}/research-requests"
        assert client.post(path, json=_research_payload("market", "Map the initial market context.")).status_code == 401
        assert client.post(
            path,
            json={"research_type": "unsupported", "objective": "This request must fail validation."},
            headers=owner_headers,
        ).status_code == 422
        generated = client.post(
            path,
            json=_research_payload("market", "Map the initial market context."),
            headers={**owner_headers, "X-Request-ID": "research-generate"},
        )
        assert generated.status_code == 201
        result = generated.json()
        assert result["request"]["status"] == "review"
        artifact = result["artifact"]
        assert artifact["research_type"] == "market"
        assert artifact["source_strategy_brief_id"] == upstream.strategy_id
        assert artifact["generation_metadata"]["evidence_mode"] == (
            "ai_derived_analysis_based_on_existing_product_context"
        )
        assert artifact["sources"][0]["source_type"] == "persisted_product_fact"
        assert artifact["claims"][0]["provenance_type"] == "ai_inference"
        assert artifact["claims"][0]["source_ids"] == [artifact["sources"][0]["id"]]
        assert provider.contexts[0].product.id == upstream.product_id
        assert provider.contexts[0].brand_profile is not None
        assert provider.contexts[0].brand_profile.brand_name == "Workflow Evidence"
        assert provider.contexts[0].marketing_brief.id == upstream.strategy_id

        artifacts_path = f"/api/v1/workspaces/{workspace_id}/products/{upstream.product_id}/research-artifacts"
        assert client.get(artifacts_path, headers=owner_headers).json()[0]["id"] == artifact["id"]
        assert client.get(f"{artifacts_path}/{artifact['id']}", headers=owner_headers).json()["id"] == artifact["id"]

        tasks = client.get(f"/api/v1/workspaces/{workspace_id}/tasks", headers=owner_headers)
        research_task = next(task for task in tasks.json() if task["task_type"] == "research.market")
        assert research_task["status"] == "completed"
        assert set(research_task) == {
            "id", "workspace_id", "task_type", "status", "error_code", "created_at", "started_at", "completed_at"
        }
        assert "input_payload" not in research_task and "output_payload" not in research_task

        async def persisted_records() -> tuple[
            ResearchRequest, ResearchArtifact, ResearchSource, ResearchClaim, ResearchClaimEvidence, TaskJob
        ]:
            async with app.state.database.session_factory() as session:
                request = await session.get(ResearchRequest, result["request"]["id"])
                persisted_artifact = await session.get(ResearchArtifact, artifact["id"])
                source = await session.scalar(select(ResearchSource))
                claim = await session.scalar(select(ResearchClaim))
                evidence = await session.scalar(select(ResearchClaimEvidence))
                task = await session.get(TaskJob, research_task["id"])
                assert all((request, persisted_artifact, source, claim, evidence, task))
                return request, persisted_artifact, source, claim, evidence, task  # type: ignore[return-value]

        request, persisted_artifact, source, claim, evidence, task = asyncio.run(persisted_records())
        assert request.source_strategy_brief_id == upstream.strategy_id
        assert persisted_artifact.research_request_id == request.id
        assert source.research_artifact_id == persisted_artifact.id
        assert claim.research_artifact_id == persisted_artifact.id
        assert evidence.research_claim_id == claim.id and evidence.research_source_id == source.id
        assert task.input_payload == {
            "product_id": upstream.product_id,
            "research_request_id": request.id,
            "research_type": "market",
            "marketing_brief_id": upstream.strategy_id,
        }
        assert task.output_payload == {"research_artifact_id": persisted_artifact.id}

        approval_path = f"{artifacts_path}/{artifact['id']}/approval-requests"
        approval = client.post(
            approval_path, headers={**owner_headers, "X-Request-ID": "research-approval-request"}
        )
        assert approval.status_code == 201
        decision_path = f"{approval_path}/{approval.json()['id']}/decision"
        assert client.post(
            decision_path, json={"decision": "approved"}, headers=owner_headers
        ).status_code == 403
        decision = client.post(
            decision_path,
            json={"decision": "approved", "note": "Accepted for internal planning, not claim verification."},
            headers={**reviewer_headers, "X-Request-ID": "research-approval-decision"},
        )
        assert decision.status_code == 200 and decision.json()["status"] == "approved"
        assert client.get(f"{artifacts_path}/{artifact['id']}", headers=owner_headers).json()["status"] == "approved"

        events = client.get(f"/api/v1/workspaces/{workspace_id}/audit-events", headers=owner_headers).json()
        actions = [event["action"] for event in events]
        assert {
            "research.requested",
            "research.completed",
            "research.artifact_persisted",
            "research.approval_requested",
            "research.approved",
        }.issubset(actions)
        research_events = [event for event in events if event["action"].startswith("research")]
        assert all(event["actor_type"] == "user" and event["actor_id"] for event in research_events)
        assert research_events[0]["request_id"] == "research-generate"
        assert research_events[-2]["request_id"] == "research-approval-request"
        assert research_events[-1]["request_id"] == "research-approval-decision"


def test_research_provider_failures_are_safe_and_observable(tmp_path: Path) -> None:
    app = create_app(
        database_url=f"sqlite+aiosqlite:///{tmp_path / 'research-invalid.db'}",
        initialize_schema_for_tests=True,
        strategy_provider=TestStrategyProvider(),
        research_provider=InvalidResearchProvider(),
        auth_secret=TEST_AUTH_SECRET,
    )
    with TestClient(app) as client:
        owner_headers = provision_test_user(client, "research-failure-owner@example.test")
        workspace_id = client.post(
            "/api/v1/workspaces", json={"name": "Research failures workspace"}, headers=owner_headers
        ).json()["id"]
        reviewer_headers = provision_workspace_member(
            client, "research-failure-reviewer@example.test", workspace_id, "admin"
        )
        upstream = _create_product_and_approved_strategy(
            client, workspace_id, owner_headers, reviewer_headers,
            name="Failure Evidence", description="research-failure-marker", audience="Safe readers", brand_name="Failure Evidence"
        )
        invalid = client.post(
            f"/api/v1/workspaces/{workspace_id}/products/{upstream.product_id}/research-requests",
            json=_research_payload("audience", "Map audience evidence carefully."),
            headers=owner_headers,
        )
        assert invalid.status_code == 502
        assert invalid.json()["detail"] == "Research provider returned invalid source-aware output"
        task = next(
            task for task in client.get(f"/api/v1/workspaces/{workspace_id}/tasks", headers=owner_headers).json()
            if task["task_type"] == "research.audience"
        )
        assert task["status"] == "failed" and task["error_code"] == "invalid_provider_output"
        assert "input_payload" not in task and "output_payload" not in task

    unavailable_app = create_app(
        database_url=f"sqlite+aiosqlite:///{tmp_path / 'research-unavailable.db'}",
        initialize_schema_for_tests=True,
        strategy_provider=TestStrategyProvider(),
        auth_secret=TEST_AUTH_SECRET,
    )
    with TestClient(unavailable_app) as client:
        owner_headers = provision_test_user(client, "research-unavailable-owner@example.test")
        workspace_id = client.post(
            "/api/v1/workspaces", json={"name": "Unavailable research workspace"}, headers=owner_headers
        ).json()["id"]
        reviewer_headers = provision_workspace_member(
            client, "research-unavailable-reviewer@example.test", workspace_id, "admin"
        )
        upstream = _create_product_and_approved_strategy(
            client, workspace_id, owner_headers, reviewer_headers,
            name="Unavailable Evidence", description="research-unavailable-marker", audience="Safe readers", brand_name="Unavailable Evidence"
        )
        unavailable = client.post(
            f"/api/v1/workspaces/{workspace_id}/products/{upstream.product_id}/research-requests",
            json=_research_payload("competitor", "Map only explicitly supplied competitor context."),
            headers=owner_headers,
        )
        assert unavailable.status_code == 503
        task = next(
            task for task in client.get(f"/api/v1/workspaces/{workspace_id}/tasks", headers=owner_headers).json()
            if task["task_type"] == "research.competitor"
        )
        assert task["error_code"] == "provider_unavailable"


def test_research_is_product_agnostic_and_workspace_isolated(tmp_path: Path) -> None:
    provider = DeterministicResearchProvider()
    app = create_app(
        database_url=f"sqlite+aiosqlite:///{tmp_path / 'research-portability.db'}",
        initialize_schema_for_tests=True,
        strategy_provider=TestStrategyProvider(),
        research_provider=provider,
        auth_secret=TEST_AUTH_SECRET,
    )
    fixtures = [
        ("B2B marine workflow", "marine-workflow-b2b-marker", "Marine survey operations", "TideGrid", "market"),
        ("Consumer nutrition", "consumer-nutrition-marker", "Pet owners", "PawPlate", "competitor"),
        ("Local care service", "local-care-service-marker", "Local patients", "Harbor Dental", "audience"),
        ("Community toolkit", "community-toolkit-marker", "Community organizers", "Sunframe", "market"),
    ]
    with TestClient(app) as client:
        owner_headers = provision_test_user(client, "research-portability-owner@example.test")
        workspace_id = client.post(
            "/api/v1/workspaces", json={"name": "Research portability workspace"}, headers=owner_headers
        ).json()["id"]
        reviewer_headers = provision_workspace_member(
            client, "research-portability-reviewer@example.test", workspace_id, "admin"
        )
        generated: list[tuple[UpstreamProduct, dict[str, object], str]] = []
        for name, marker, audience, brand, research_type in fixtures:
            upstream = _create_product_and_approved_strategy(
                client, workspace_id, owner_headers, reviewer_headers,
                name=name, description=marker, audience=audience, brand_name=brand
            )
            response = client.post(
                f"/api/v1/workspaces/{workspace_id}/products/{upstream.product_id}/research-requests",
                json=_research_payload(research_type, f"Create a scoped {research_type} research artifact."),
                headers=owner_headers,
            )
            assert response.status_code == 201
            generated.append((upstream, response.json(), marker))
        assert len(provider.contexts) == len(fixtures)
        for index, (upstream, result, marker) in enumerate(generated):
            context = provider.contexts[index]
            assert context.product.id == upstream.product_id
            assert context.marketing_brief.id == upstream.strategy_id
            assert marker in context.product.description
            other_markers = {item[2] for item in generated if item[2] != marker}
            assert all(other_marker not in str(context) for other_marker in other_markers)
            artifacts_path = f"/api/v1/workspaces/{workspace_id}/products/{upstream.product_id}/research-artifacts"
            assert [item["id"] for item in client.get(artifacts_path, headers=owner_headers).json()] == [result["artifact"]["id"]]
        first_upstream, first_result, _ = generated[0]
        second_upstream, _, _ = generated[1]
        wrong_product = client.get(
            f"/api/v1/workspaces/{workspace_id}/products/{second_upstream.product_id}/research-artifacts/"
            f"{first_result['artifact']['id']}",
            headers=owner_headers,
        )
        assert wrong_product.status_code == 404

        outsider_headers = provision_test_user(client, "research-outside-workspace@example.test")
        assert client.post(
            "/api/v1/workspaces", json={"name": "Separate research workspace"}, headers=outsider_headers
        ).status_code == 201
        first_path = f"/api/v1/workspaces/{workspace_id}/products/{first_upstream.product_id}"
        assert client.get(f"{first_path}/research-artifacts", headers=outsider_headers).status_code == 403
        assert client.get(
            f"/api/v1/workspaces/{workspace_id}/tasks", headers=outsider_headers
        ).status_code == 403
        assert client.post(
            f"{first_path}/research-requests",
            json=_research_payload("market", "This request must be denied across workspaces."),
            headers=outsider_headers,
        ).status_code == 403
        approval = client.post(
            f"{first_path}/research-artifacts/{first_result['artifact']['id']}/approval-requests",
            headers=owner_headers,
        )
        assert approval.status_code == 201
        assert client.post(
            f"{first_path}/research-artifacts/{first_result['artifact']['id']}/approval-requests/"
            f"{approval.json()['id']}/decision",
            json={"decision": "approved"},
            headers=outsider_headers,
        ).status_code == 403
