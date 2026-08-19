---
name: production-readiness
description: "Assess a scoped release for operational readiness and produce a human approval gate; never deploy."
---

# Production readiness

Use immediately before a proposed production release, campaign activation, or external workflow enablement. It produces a go/no-go recommendation and evidence gaps; it never deploys or activates.

Read the shared [operating contract](../_shared/references/operating-contract.md) and [artifact schema](../_shared/references/artifact-schema.md).

## Inputs

Require tenant/release scope, artifact versions, environment, change set, test evidence, security review, observability, data/privacy impact, external-action impact, rollback plan, owner/on-call, and approval records.

## Deliverable

Produce a release gate with pass/fail/unknown checks for functionality, tests, security, tenant isolation, performance, accessibility, observability, data migration, external-action approvals, runbook, rollback, and post-release monitoring. Include a concise human approval packet and explicit no-go blockers.

## Tool boundary and validation

Do not deploy, enable integrations, publish content, spend money, or modify production. Treat missing evidence as unknown rather than pass. Validate actual test results, rollback ownership, alert/metric coverage, approval authenticity, and tenant scope; stop with no-go status for an unresolved critical or high-risk item.
