# Roadmap

**STATUS: ACTIVE — master autonomous build directive governs execution.**

## Scope reactivation — 2026-08-19

The latest user instruction restores this task as the dedicated Digital Growth OS task. Execute the user-approved roadmap incrementally, safely, and only for this repository. The prior temporary stop record is historical.

## Environment and repository audit — COMPLETE WITH DOCKER SANDBOX BLOCKER

The canonical root is A:\\Digital-Growth-OS. Git, Node/npm, Python/pip, Docker CLI/Compose, GitHub CLI, Git LFS, Codex CLI, and VS Code resolve in the active Codex environment. Docker daemon access is denied to this sandbox, so Compose and container validation remain pending here; this does not block non-Docker foundation work.

## Phase 1 — Architecture and foundation — IN PROGRESS

1. Architecture, decisions, security model, and milestone ledger.
2. Frontend and backend foundations, configuration, testing, and Docker Compose definition.
3. PostgreSQL persistence, Alembic migration, tenancy/authentication foundation, approval/audit/task models, AI provider abstraction, and dashboard shell.
4. Phase quality gate: relevant lint, type, test, build, migration, local health, and Docker checks where the environment permits.

## Phase 2 — First complete vertical slice — COMPLETE (provider-independent validation)

Create a workspace-scoped product and brand profile; generate, validate, and persist a typed marketing brief; display it in the frontend; record human review/approval and audit events; prove the workflow with automated tests. The tenant-scoped product-brand-profile persistence, API, audit trail, accessible dashboard form, and authenticated end-to-end test path are complete and validated with a deterministic test-only provider. A real provider remains explicitly unavailable without approved configuration; runtime user onboarding is also not yet implemented.

## Phase 3 — SEO Agent — COMPLETE (provider-independent validation)

The first specialized agent is a workspace/product-scoped, provider-independent SEO strategy workflow that uses persisted product, brand, and approved strategy context; creates an observable task; validates and versions a typed strategy artifact and context snapshot; supports separate authorized review; and records verified audit events. The dashboard uses the real authenticated API and displays empty, error, generated, and approval states. Existing SEO skills are reusable guardrails, not external providers. No search metrics, crawling, publishing, or website changes are in scope. The complete slice is proven only with deterministic injected test providers, including four materially different products plus same-workspace and cross-workspace isolation tests. Real provider configuration and runtime user onboarding remain intentionally unavailable.

## Phase 4 — Content Agent vertical slice — COMPLETE (provider-independent validation)

The Content Agent produces a typed Content Brief and reviewable, versioned article Content Draft from an authenticated workspace/product, optional persisted brand profile, approved marketing brief, approved SEO strategy, and typed Content Request. It creates an observable `content.generate` task, validates provider output and obvious unsupported factual claims, persists direct request/brief/draft/task/upstream provenance, and reuses the server-enforced non-self owner/admin approval rule plus verified audit events. The real API-backed dashboard renders request, loading, empty, error, brief/draft review, approval, rejection, and history states. Deterministic tests prove full authenticated E2E, safe task summaries, failure handling, cross-workspace denial, product-route isolation, and data-driven operation for unrelated B2B and consumer products. No CMS, research provider, external communication, publishing, or spend integration exists.

## Phase 5 — Research Agent vertical slice — COMPLETE (provider-independent validation)

The Research Agent accepts typed market, competitor, and audience requests only for an authenticated workspace/product with an approved marketing brief. It creates an observable `research.market`, `research.competitor`, or `research.audience` task; validates and persists a versioned research artifact; links typed claims to normalized source/evidence records; surfaces AI-derived versus provider-supplied external evidence mode; supports separate authorized review; and records verified audit events. The dashboard uses the real API and renders request, loading, empty, error, results, provenance, gaps, history, approved, and rejected states. Deterministic provider tests prove four unrelated products, same-workspace isolation, cross-workspace denial, provider failures, and fabricated-external-source metadata rejection. No live web research provider, external credential, scraping, publishing, spend, or external action exists.

## Subsequent phases — NOT STARTED

6. Content revision and explicit approval-gated publishing architecture.
7. Website and landing-page capability.
8. Creative capability.
9. Advertising drafts, approvals, and provider abstractions.
10. Social workflow.
11. Analytics, CRO, experimentation, and orchestrated growth workflows.
12. Product-wide security, accessibility, performance, documentation, and production-readiness review.

Each phase remains incomplete until its relevant quality gate passes. External integrations, publication, and spend remain explicitly approval-gated.
