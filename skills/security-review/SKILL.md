---
name: security-review
description: "Review a scoped artifact or change for tenant isolation, secrets, privacy, authorization, and external-action risks."
---

# Security review

Use for a bounded review of an approved design, code change, workflow, integration contract, or release packet. It does not authorize a release or run intrusive testing.

Read the shared [operating contract](../_shared/references/operating-contract.md), [artifact schema](../_shared/references/artifact-schema.md), and security guidance in [source guidance](../_shared/references/source-guidance.md).

## Inputs

Require tenant/system scope, artifact version, data classification, trust boundaries, authentication/authorization model, external actions, deployment context, known dependencies, and test evidence. Never request secrets; use redacted configuration shapes.

## Deliverable

Produce a draft threat/risk register with asset, boundary, finding, evidence, severity rationale, remediation, owner, verification test, and residual risk. Cover tenant isolation, least privilege, secret handling, auditability, data minimization, approval enforcement, input trust, logging, and rollback.

## Tool boundary and validation

Do not scan systems, change configuration, access accounts, or exploit a vulnerability without separate authorization. Validate that findings are tied to observed evidence and that high-risk changes have a testable remediation. Stop/escalate on exposed credentials, cross-tenant access, unauthorized external action, or unapproved production access.
