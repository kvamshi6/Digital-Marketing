---
name: website-development
description: "Plan or implement an approved website change with testable accessibility, performance, and rollback criteria."
---

# Website development

Use only when a website change is explicitly authorized. Translate approved design and content artifacts into a small implementation plan or scoped code change; do not assume deployment authority.

Read the shared [operating contract](../_shared/references/operating-contract.md), [artifact schema](../_shared/references/artifact-schema.md), and [source guidance](../_shared/references/source-guidance.md).

## Inputs

Require tenant/site and repository scope, approved design/content version, target route or component, technology constraints, acceptance criteria, analytics/privacy requirements, and rollback owner.

## Deliverable

Produce a change plan with affected files/interfaces, component and semantic behavior, test plan, performance budget, event contract, migration/rollback notes, and release approval packet. When coding is authorized, make only the scoped change and report actual validation results.

## Tool boundary and validation

Never deploy, merge, change production configuration, enable tracking, or use secrets without explicit approval. Run relevant local tests, type checks, linting, and accessibility/performance checks when available; report failures plainly and fix scoped root causes when authorized. Stop on absent approval, unclear tenant scope, or missing rollback/testing capability.
