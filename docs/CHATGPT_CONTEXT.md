# ChatGPT Context

## Current authoritative state — 2026-08-19

This section supersedes older bootstrap-only statements below, which remain only as history. Digital Growth OS is the sole scope for this task. The canonical root is `A:\Digital-Growth-OS`; do not move, copy, rename, delete, or recreate it elsewhere.

Before material work, read [MASTER_DIRECTIVE.md](MASTER_DIRECTIVE.md), then the canonical directive it identifies, along with `AGENTS.md` and the current project ledger.

- **Current milestone:** Phase 5 Research Agent complete and product-portability-validated under the master autonomous build directive.
- **Application development:** started; Phase 1 foundation, Phase 2 marketing strategy slice, Phase 3 provider-independent SEO slice, Phase 4 provider-independent Content slice, and Phase 5 provider-independent Research slice are implemented and validated.
- **Frontend:** Next.js 16 TypeScript/Tailwind local workflow for workspace/product/brand, strategy/SEO review, product-scoped Content requests, and source-aware Research requests. The accessible Research panel calls real versioned APIs and displays request, empty, loading, error, artifact, source/provenance, approved, and rejected states without seeded runtime content or external actions. Lint and production build pass.
- **Backend:** FastAPI service with authenticated tenant-scoped workspace/product/brand-profile CRUD, verified-actor audit writes, migrations through `20260819_0009`, task-backed `SeoAgent`, `ContentAgent`, and `ResearchAgent` execution, typed provider-output validation, safe task-status responses, and server-side approval authorization. Twenty-five tests and complete offline PostgreSQL migration SQL validation pass.
- **Authentication/authorization:** protected workspace routes now require a configured signed bearer token for an existing local user and a matching workspace membership. The app has no runtime account creation or token-issuing endpoint; tests seed local users directly and mint test-only tokens. Missing auth configuration fails closed. Alembic revision `20260819_0002` adds users, memberships, and audit actor IDs.
- **Not implemented:** runtime user onboarding/token issuance, a real configured AI provider, integrations, publishing, ad spend, deployment, or production operations. Only automated tests inject a deterministic provider double. Approval transitions cannot authorize an external action.
- **Approval boundary:** all external, publishing, financially consequential, and account-changing actions remain explicitly human-gated.
- **Vertical-slice proof:** a test-only injected provider proves authenticated workspace/product/brand creation through a persisted brand-aware brief and durable task, followed by a separate authorized approval and verified audit trail. It also proves unauthenticated (`401`) and cross-workspace (`403`) denial paths.
- **Still unavailable:** real AI provider configuration, runtime user onboarding/token issuance, Docker runtime startup/health verification in this sandbox, and all external publishing/spend actions.
- **Completed SEO slice:** authenticated workspace/product/brand → approved marketing brief → `seo.strategy.generate` task → typed persisted SEO strategy → safe task summary → separate authorized decision → verified audit trail. Real providers remain unavailable by default; tests use deterministic injected doubles. `seo-audit` and `keyword-strategy` are reused as guarded evidence constraints, not runtime integrations.
- **SEO portability proof:** one unchanged generic SEO workflow successfully processes B2B SaaS, consumer product, local service, and arbitrary fourth-product fixtures in the same workspace. Their unique product/brand/audience/positioning/brief markers are asserted in individual snapshots and absent from all other artifacts. A separate workspace user is denied all tested SEO artifact, task, generation, and approval routes. No fixture product names occur in runtime backend/frontend source.
- **Completed Content slice:** authenticated workspace/product/brand → approved marketing brief → approved SEO strategy → `content.generate` task → typed Content Brief → versioned Content Draft → safe task summary → separate authorized decision → verified audit trail. Content is article-first, evidence-limited, and internal only. Real providers remain unavailable by default; tests use deterministic injected doubles.
- **Content portability proof:** the unchanged generic workflow processes unrelated B2B operations software and consumer garden products in one workspace. Product A's brand and approved SEO ID are absent from Product B's provider context; Product A artifacts cannot be read through Product B routes; and a different workspace user is denied content read, generation, and approval routes.
- **Completed Research slice:** authenticated workspace/product/brand → approved marketing brief → `research.market`/`research.competitor`/`research.audience` task → typed, versioned Research Artifact → normalized claims, sources, and claim-evidence provenance → safe task summary → separate authorized decision → verified audit trail. External sources require URL/retrieval metadata, externally sourced claims require linked external evidence, and no-source results are explicitly AI-derived product-context analysis. Real providers remain unavailable by default; tests use deterministic injected doubles.
- **Research portability proof:** one generic implementation processes four unrelated B2B, consumer, local-service, and community-toolkit products in one workspace. Their context markers are isolated from every other provider context/artifact; wrong-product artifact access returns `404`; and a different workspace user is denied research read, generation, task retrieval, and approval routes.
- **Next goal (not started):** Website Agent.
- **Project-local skills:** remain under `A:\Digital-Growth-OS\skills\`; `content-brief-generation` and `content-draft-generation` are real, constrained Content Agent skills, and Research reuses `product-research` and `competitor-research` for evidence constraints. The remaining inherited skills are guarded guidance rather than live integrations.
- **Environment:** frontend lint/build and backend lint/tests pass. Docker daemon validation remains blocked only in this sandbox by denied Docker configuration/named-pipe access.
- **Git and security:** the GitHub app is connected as `kvamshi6`; the local GitHub CLI remains unauthenticated. A user-directed local initial commit exists. There is no Git remote, push, secret, external call, publication, spend, or deployment.
- **CORS:** disabled by default. The local frontend origin may be allowed only through an explicit, non-secret JSON `CORS_ALLOWED_ORIGINS` list; credentials are disabled and restricted browser requests may use `Authorization`, `Content-Type`, and `X-Request-ID` with `GET`, `POST`, and `PUT`.

## Scope reactivation

The latest user instruction restores this task as the single, dedicated Digital Growth OS task. Continue only the user-approved roadmap and master directive for this repository. The former temporary bootstrap-only stop is historical; unrelated projects and requests must not be mixed into this task.

## Active master directive

The master autonomous build directive is the current operating instruction. It authorizes architecture, implementation, testing, debugging, local development, and documentation through the roadmap while preserving explicit human approval for external publishing, spend, external communications, deployments, and destructive production actions. Earlier bootstrap-only and wait-for-instruction language is historical and overridden.

The project is now through the completed Phase 5 Research vertical slice. Project skills remain repository-local at A:\\Digital-Growth-OS\\skills\\; inherited skills are retained as guarded draft-artifact guidance and are integrated only when an implemented workflow justifies them.

## Project-local skills foundation

Twenty-one reusable skills have been added under the canonical, repository-versioned path "A:\Digital-Growth-OS\skills\" for research, strategy, content, web, creative, advertising, measurement, security, and production-readiness work. They are documented in [SKILLS.md](SKILLS.md). No project skill is installed or maintained in a user-global Codex skill directory. Each produces drafts or approval packets only; none is an implemented application agent, an external integration, or approval to publish, deploy, authenticate, or spend money.

Application development has **NOT started**. Architecture approval and Milestone 1 authorization remain required.

## Approved project state

Digital Growth OS is a bootstrap-only repository. Bootstrap Steps 1–9 have been completed, and **application development has NOT started**.

## Project-root configuration

**CANONICAL_ROOT: `A:\Digital-Growth-OS`**

`A:\Digital-Growth-OS` is the permanent and only project workspace. The previous reference to `A:\AI\Digital-Growth-OS` was incorrect and must not be treated as a project root.

Do not move, copy, rename, delete, or recreate the project elsewhere without explicit user approval.

## Current milestone

**Bootstrap / Environment Setup — Steps 1–9 complete.**

Milestone 1 has not been authorized and must not be started without explicit user instruction.

## Completed work

- Created the required reserved directories for future work only.
- Initialized an empty local Git repository; no commits, remotes, repositories, or pushes were created.
- Created `.gitignore` and a placeholder-only `.env.example`.
- Created bootstrap documentation, `AGENTS.md`, and `CODEX_CONTEXT.md`.
- Remediated the Windows development environment with official Git, Python, Docker Desktop, GitHub CLI, Git LFS, VS Code, and npm-installed Codex CLI; see [ENVIRONMENT.md](ENVIRONMENT.md).
- Repaired the user-level PATH, initialized Git LFS, and added the minimum Git safe-directory entry for this repository.
- GitHub CLI is installed, but authentication has not been performed.
- Verified no Git remote is configured.

## Architecture constraints

- No frontend, backend, database schema, AI agents, orchestrator, integrations, authentication, analytics, or deployment implementation exists.
- The top-level directories reserve future organizational areas only; they do not represent approved architecture or functional components.
- Architecture review must precede Milestone 1 implementation.
- Prefer modular, maintainable boundaries and small validated changes when future work is authorized.

## Engineering and security constraints

- Follow [AGENTS.md](../AGENTS.md) and the security rules in [SECURITY.md](SECURITY.md).
- Never hard-code, expose, copy, or commit secrets, credentials, tokens, API keys, or connection strings.
- Do not install software, configure external services, create remotes, commit, push, spend money, publish content, or delete data without explicit approval.
- Inspect existing code and documentation before changing them; write and run relevant tests when functionality is implemented.
- Do not represent untested integrations or incomplete work as production-ready.

## Current environment and blockers

- The Windows user environment passes Git `2.55.0.windows.3`, Node.js `24.19.0`, npm `11.17.0`, Python `3.13.15`, pip `26.2.1`, Docker CLI `29.7.2`, Docker Compose `v5.4.0`, GitHub CLI `2.97.0`, Git LFS `3.7.1`, Codex CLI `0.147.0`, and VS Code `1.132.0`.
- Docker Desktop is installed, but its Linux daemon is stopped because WSL 2 is absent. Enabling the required Windows features was denied with error `740` because this Codex process is not an Administrator.
- The active Codex process retains its pre-remediation PATH. Restart Codex before expecting its direct shell commands to resolve the new user-level installations; this is distinct from the verified Windows user environment.
- Git now trusts `A:/Digital-Growth-OS` through the minimum user-level `safe.directory` entry, and `git status` succeeds.
- GitHub authentication is **NOT CONFIGURED**. Do not authenticate unless explicitly instructed; the future manual command is `gh auth login`.

## Recommended next action

Wait for explicit user instruction. Do not begin architecture review, Milestone 1, or application development. Before future Docker work, complete the documented Administrator WSL 2 action and restart Codex.

## Active Codex-process command results before restart (2026-08-19)

| Command | Classification | Result |
| --- | --- | --- |
| `git --version` | AVAILABLE | `2.53.0.windows.3` |
| `node --version` | NOT AVAILABLE | Command not found. |
| `npm --version` | NOT AVAILABLE | Command not found. |
| `python --version` | NOT AVAILABLE | Command not found. |
| `pip --version` | NOT AVAILABLE | Command not found. |
| `docker --version` | NOT AVAILABLE | Command not found. |
| `docker compose version` | NOT AVAILABLE | Docker command not found. |
| `gh --version` | NOT AVAILABLE | Command not found. |
| `codex --version` | BLOCKED BY SANDBOX/PERMISSION | Launcher found; execution denied. |

This table reflects the currently active Codex process, whose PATH predates remediation. It does not indicate missing Windows installations. Direct `git status --short` reports only untracked bootstrap artifacts: `.env.example`, `.gitignore`, `AGENTS.md`, and `docs/`. No Git remote is configured. GitHub authentication is not configured because no authentication was performed.
