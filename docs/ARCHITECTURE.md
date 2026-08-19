# Architecture

**STATUS: Phase 1 architecture approved by the master autonomous build directive; implementation in progress.**

## Scope reactivation — 2026-08-19

The latest user instruction restores this task as the dedicated Digital Growth OS task and reactivates the master directive. The architecture below is the active implementation guide. The prior temporary bootstrap-only stop is historical.

## Active goal

Build a production-quality, reusable, multi-product Digital Growth OS that coordinates modular AI-assisted growth capabilities while keeping financially consequential and external publishing actions behind explicit human approval.

## System shape

The repository is a modular monorepo. A Next.js and TypeScript frontend in frontend/ presents workspace-scoped workflows. A FastAPI and Python backend in backend/ owns validation, authorization, approval enforcement, orchestration, provider access, audit logging, and persistence. PostgreSQL is the production data store and Alembic owns schema migrations. Docker Compose will provide reproducible local services when this execution context can access the Docker daemon.

The frontend communicates only through versioned backend APIs. Route handlers stay thin; application services coordinate domain operations; repositories isolate persistence; provider and integration adapters sit behind internal interfaces.

## Core boundaries

- **Identity and tenancy:** Users belong to workspaces. Every persisted product-facing resource is workspace scoped and backend authorization verifies that boundary.
- **Product domain:** A product is persisted configuration, not application logic. Products own a brand profile and can own marketing briefs, campaigns, research artifacts, and future growth state.
- **Workflow domain:** Tasks represent observable units of work with queued, running, completed, failed, cancelled, or retrying state. Workflows compose tasks without hidden global state.
- **AI domain:** Application services depend on an internal AI provider interface. An OpenAI adapter is the first concrete provider. Missing credentials produce an explicit unavailable state; test doubles are confined to automated tests.
- **Approval domain:** Approval is a server-side, persisted state machine. A missing or rejected approval prevents external side effects. Draft generation and local analysis do not need an approval.
- **Audit domain:** Server-controlled audit events record actor, action, resource, timestamp, correlation context, approval relationship, result, and safe metadata. Secrets and raw credentials are never logged.
- **Skill domain:** Repository-versioned project skills live only in A:\\Digital-Growth-OS\\skills\\. Existing skills are reusable guarded draft-artifact guidance, not live integrations or runtime agents. Future runtime skills must be justified by implemented workflows.

## Initial implementation layers

1. **API transport:** FastAPI routers, Pydantic request/response contracts, dependency injection, correlation IDs, health/readiness endpoints, and safe error mapping.
2. **Application services:** Product creation, marketing-brief generation, review/approval, audit writes, and workflow/task coordination.
3. **Domain models:** Typed product, brand, marketing brief, approval, audit event, and task concepts with explicit lifecycle states.
4. **Infrastructure:** SQLAlchemy repositories, Alembic migrations, PostgreSQL configuration, structured logging, provider adapters, and test fixtures.
5. **Frontend:** Accessible dashboard shell, product creation and detail views, marketing-brief review, approval state, loading/error/empty states, and typed API client.

### Implemented persistence boundary

The migrations define workspace-scoped `products`, one-to-one `brand_profiles`, `strategy_briefs`, `approval_requests`, `task_jobs`, and `audit_events` tables. The active API exposes authenticated workspace/product/brand-profile mutations and reads plus workspace-scoped audit-event reads. Each current mutation writes an audit event inside the same database transaction and records only safe metadata, the correlation ID, and the verified actor. Database endpoints return an explicit unavailable result unless `DATABASE_URL` is configured. Protected routes fail closed without configured authentication and require an existing local user plus workspace membership.

## First vertical slice

The first end-to-end workflow is product creation through a stored, typed marketing brief and human review/approval:

Product draft → product validation → persisted product/brand profile → AI provider request → typed brief validation → persisted brief/task/audit event → frontend review → persisted approval/audit event.

When no live AI credentials exist, the real provider returns a documented unavailable result. Tests exercise the same workflow using an injected test double and must label it as such; the application must never represent it as a live provider response.

The initial strategy endpoint follows this rule: its default provider returns `503` without an approved, configured real adapter. A deterministic provider exists only inside automated tests. Strategy approvals use a persisted, single-decision server-side transition and verified-actor audit record. Only workspace owners/admins who did not request that approval may decide it. Decisions can approve a local draft state only and cannot unlock external publishing, spend, or account changes.

The initial frontend is a client-side local-review interface that invokes only the versioned backend API. It has no sample strategy data and displays the backend unavailable response when no real provider is configured. A product-brand form sends only validated name, positioning, and voice fields to the authenticated workspace API and renders the safe response it receives. CORS is disabled by default; a non-secret JSON allowlist is required to permit the local frontend origin, credentials remain disabled, and the restricted methods are `GET`, `POST`, and `PUT` with only `Authorization`, `Content-Type`, and `X-Request-ID` request headers allowed.

### Durable local task boundary

`task_jobs` are workspace-scoped, persisted records with `queued`, `running`, `completed`, `failed`, or `cancelled` states. Creation/listing requires workspace membership and creates an audit event containing the verified actor and correlation ID. Internal transition rules allow only queued → running/cancelled and running → completed/failed/cancelled; invalid transitions are rejected. A typed local handler protocol defines the future execution boundary, but no worker queue, scheduler, provider call, or runtime execution endpoint exists yet.

Strategy generation now creates a `strategy.generate` task, records queued/running transitions, and completes it with the persisted brief ID. Its typed provider boundary receives the product's optional persisted brand profile, and the stored brief input snapshot retains the safe brand data used for reproducibility. If the configured provider is unavailable, the same task fails with the safe `provider_unavailable` code before the API returns `503`. This remains a synchronous application-service workflow, not a queue or worker.

The local dashboard includes an accessible task-status panel backed by the authorized workspace task API. Both the dashboard and API response contract expose only task type, lifecycle, timestamps, and safe error code; persisted task input/output payloads are not serialized to clients. It has manual refresh only—no background polling or client-side execution.

## Security and operations

All external inputs use typed validation. Authorization and approval enforcement occur in backend services, not only in UI controls. Configuration comes from ignored environment files. The design reserves CORS, rate limiting, CSRF for cookie-based flows, secure headers, SSRF-safe URL ingestion, and upload controls for the relevant future capabilities.

Structured logs include request, task, workflow, and agent-execution identifiers when available. Health reports process health; readiness reports dependency readiness without exposing configuration values. Long-running provider or integration actions move behind the task abstraction when the workflow justifies asynchronous processing.

## Non-goals for the first foundation

No live advertising integration, publication, external communication, spend, external authentication, deployment, or product-specific branching is part of the foundation. The existing skills are retained as documented repository assets; no additional skills or empty agents will be created until an implemented capability uses them.

## SEO Agent boundary — active milestone

The first specialized agent is a provider-independent SEO Agent. Its `SeoAgent` execution boundary accepts only an authorized workspace/product plus persisted product, brand profile, and approved marketing-brief context. It creates a durable `seo.strategy.generate` task, validates provider output into the typed `SeoStrategyContent` contract before persistence, persists a versioned workspace/product SEO strategy artifact with an immutable input snapshot, and records a separate human review decision and verified audit trail. Invalid provider output and unavailable/failed providers transition the observable task to a safe failure state. It does not retrieve search metrics, crawl sites, modify websites, publish content, or claim external SEO data.

The minimum persisted SEO concept is a versioned `seo_strategy` artifact. Its flexible analytical sections are stored as validated structured JSON, while workspace/product identity, task provenance, provider metadata, version, status, timestamps, and approval relationship remain queryable fields. The agent contract has explicit input context, typed output, task lifecycle, authorization, validation, safe failure handling, and audit context. Existing repository-local `seo-audit` and `keyword-strategy` skills provide the reusable draft/evidence constraints for this workflow; no new skill is justified until an implemented sub-capability needs one.

## Content Agent boundary — active milestone

The Content Agent is a provider-independent, task-backed application-service boundary for `content.generate`. It requires an authenticated workspace member, a product belonging to that workspace, and the latest approved marketing brief and approved SEO strategy for that same product. It assembles only that product's persisted product, optional brand, approved marketing, approved SEO, and typed article-request context; it never selects artifacts by name or from another product/workspace.

`content_requests` keeps explicit user intent and upstream strategy references. `content_briefs` stores validated structured editorial planning, while `content_drafts` keeps queryable title, summary, body, sections, CTA, status, revision, provider metadata, task provenance, and upstream IDs rather than reducing the finished artifact to an opaque JSON blob. Flexible brief sections and draft metadata remain typed JSON. Brief and draft providers are called through one `ContentProvider` protocol; missing configuration, invalid output, unsafe output, and provider exceptions become safe failed tasks. The first deterministic safety gate blocks obvious unsupported statistics, research findings, testimonials, certification/award, pricing, and medical-claim patterns because this slice does not perform external research.

The Content API is product-scoped for generation, history, artifact retrieval, and approval. It reuses the generic safe task-status API, existing `ApprovalRequest` model, and owner/admin/non-self decision policy. The two repository-local skills `content-brief-generation` and `content-draft-generation` document the reusable, constrained capability contracts declared by the agent. The frontend calls those versioned APIs and renders internal review only; approved content is not published, sent, deployed, or otherwise externally acted on.

## Research Agent boundary — active milestone

`ResearchAgent` is a provider-independent, task-backed application-service boundary for `research.market`, `research.competitor`, and `research.audience`. It requires an authenticated workspace member, a product belonging to that workspace, an optional same-product brand profile, and the latest approved marketing brief for that same product. It assembles only those records plus the typed user request; it cannot select upstream strategy, product, or research data from another product or workspace.

`research_requests` retains explicit user intent and scope. `research_artifacts` keeps queryable identity, research type, version, status, approved-marketing/task provenance, objective, summary, typed findings, risks, assumptions, gaps, next actions, and generation metadata. `research_sources`, `research_claims`, and `research_claim_evidence` normalize the relationship from an artifact claim to its evidence source. Source types distinguish persisted product facts, user-provided facts, AI inference, external sources, and measured platform data. External sources require provider-supplied URL and retrieval metadata; an external claim must link to an external source. With the only available deterministic test provider, all results are explicitly marked `ai_derived_analysis_based_on_existing_product_context`, never externally verified research.

The Research API is product-scoped for generation, history, artifact retrieval including nested provenance, and approval. It reuses the safe task response, verified membership checks, non-self owner/admin approval decision policy, and authenticated audit architecture. Existing `product-research` and `competitor-research` repository skills supply reusable market/ICP and named-alternative evidence constraints; no additional placeholder skill was created. The dashboard uses those live APIs and allows only internal review; acceptance does not independently verify claims or initiate any external operation.
