# Engineering Decisions

**STATUS: Phase 1 architecture decisions.**

## Scope reactivation — 2026-08-19

The latest user instruction restores this task as the dedicated Digital Growth OS task. The architecture decisions below are active for the approved Phase 1 foundation. The prior temporary bootstrap-only stop is historical.

## ADR-001 — Modular monorepo

Use frontend/ for the Next.js application and backend/ for the FastAPI application. Keep domain, application, infrastructure, and transport responsibilities distinct. This keeps frontend and API deployment boundaries independent without introducing premature multi-repository overhead.

## ADR-002 — Workspace-scoped product data

Use Workspace as the tenancy boundary. Product, brand profile, marketing brief, approval, audit event, and task records are scoped to a workspace. Product-specific behavior belongs in persisted data and never in conditional source code.

## ADR-003 — PostgreSQL with Alembic migrations

Use PostgreSQL for production persistence, SQLAlchemy for repository access, and Alembic for schema evolution. Core identities and relationships are relational; typed AI artifacts may use constrained JSON fields where their shape is inherently structured.

## ADR-004 — Provider and workflow abstractions

Application services depend on internal AI provider and workflow/task interfaces. The OpenAI adapter is concrete but isolated. Test doubles are dependency-injected only in automated tests; a missing production credential is an explicit unavailable result.

## ADR-005 — Server-side approvals and audit logging

High-impact external actions require a persisted approval checked by backend services. Audit events are server-controlled and use redacted, safe metadata. UI visibility does not replace authorization or approval enforcement.

## ADR-006 — Repository-local skills

Digital Growth OS skills remain in A:\\Digital-Growth-OS\\skills\\ and are versioned with the repository. The existing skills are retained as inherited guarded workflow guidance. No new skill or runtime agent is created until an implemented workflow proves a real reusable need.

## ADR-007 — Local development and testability

Use Docker Compose for reproducible frontend, backend, and PostgreSQL development. Keep automated backend tests able to run with controlled test doubles and a disposable test database so Docker access restrictions in a specific execution sandbox do not mask application failures.

## ADR-008 — First vertical slice before capability expansion

Complete product creation, typed marketing-brief generation, persistence, review/approval, and audit logging across frontend and backend before research, SEO, content, advertising, or orchestration expansion.

## ADR-009 — Approval decision authority

Use three minimum workspace roles: `owner`, `admin`, and `member`. All roles may use safe draft/review-request workflows within their workspace. Only owners and admins may decide a strategy approval, and the user who requested an approval may not decide it. These checks are enforced by backend services, not UI state. The requester and verified decision actor are persisted/audited; no approval can authorize an external action until a later explicit external-action policy is implemented.

## ADR-010 — Brand-aware strategy inputs and safe task status responses

The persisted product brand profile is an optional input to strategy generation. Its safe name, positioning, and voice fields are captured in the strategy brief input snapshot for reproducibility. Task records retain input/output payloads only for server-side observability; task API responses are status summaries so dashboard clients cannot retrieve those payloads.

## ADR-011 — Minimum SEO Agent artifact

Begin the SEO Agent with one versioned, workspace/product-scoped SEO strategy artifact rather than speculative tables for every future keyword, crawl, page, and recommendation concept. The artifact is generated from persisted product, optional brand, and approved marketing-brief context only. It records provenance, an immutable input snapshot, and typed AI-derived recommendations, never fabricated keyword metrics or external-search facts. Existing `seo-audit` and `keyword-strategy` project skills supply reusable evidence and validation constraints; no new skill is created until an executable sub-capability requires it. Provider output is validated before persistence and provider failures become observable failed tasks rather than silent or fabricated results.

## ADR-012 — Typed Content request, brief, and draft with existing workflow controls

Implement Content as a small, article-first vertical slice rather than a speculative multi-channel publishing system. `ContentRequest` holds explicit user intent; `ContentBrief` holds validated structured planning; and `ContentDraft` keeps core editorial fields relationally queryable alongside typed flexible sections and metadata. Every generated draft retains links to its request, brief, source task, approved marketing brief, approved SEO strategy, product, workspace, creator, version, provider, and review status. `ContentAgent` may execute only after it has loaded matching approved upstream artifacts for the selected product/workspace. It declares two real repository-local skills for brief and draft generation, validates provider output, and rejects obvious high-risk unsupported factual patterns because external research is deliberately absent. Review decisions reuse `ApprovalRequest`, verified actor audits, and non-self owner/admin authorization; approval never triggers publishing or any external side effect.

## ADR-013 — Normalized Research claim-to-evidence provenance

Implement Research as one reusable, versioned artifact model with separate request, source, claim, and claim-evidence records rather than duplicating research logic in SEO, Content, or downstream agents. The first vertical slice supports typed market, competitor, and audience requests through one `ResearchAgent`/`ResearchProvider` boundary. It loads only an authorized product, optional brand profile, approved marketing brief, and typed request. Every provider output is validated before persistence: sources have stable keys, claims and findings reference known keys, and external sources/claims require URL, retrieval timestamp, and a linked external source. This makes AI inference and persisted product context visible rather than letting them masquerade as externally verified facts. Existing product-research and competitor-research skills cover reusable evidence constraints, so no new skill is justified. Review approval records acceptance for internal planning only; it does not prove independently verified truth or authorize an external action.
