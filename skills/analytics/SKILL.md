---
name: analytics
description: "Design a privacy-aware measurement plan, event taxonomy, and reporting specification without enabling tracking."
---

# Analytics

Use to define what to measure and how to validate it across product, web, and marketing flows. It does not collect data, deploy tags, or create analytics accounts.

Read the shared [operating contract](../_shared/references/operating-contract.md), [artifact schema](../_shared/references/artifact-schema.md), and paid-media guidance in [source guidance](../_shared/references/source-guidance.md).

## Inputs

Require tenant/product scope, business decisions, conversion definitions, event sources, data classifications, consent/legal constraints, retention/ownership expectations, and current measurement gaps.

## Deliverable

Produce a draft measurement plan: metric tree, event taxonomy, property/event fields, identity and consent assumptions, primary versus observation-only conversion use, QA cases, data-quality checks, dashboard requirements, and privacy/security review points.

## Tool boundary and validation

Do not add tags, SDKs, pixels, server events, audiences, or external accounts. Minimize fields, avoid raw personal data by default, and specify why each field is needed. Validate event naming, trigger conditions, consent gate, source of truth, deduplication, failure behavior, and test-event evidence; stop when legal/privacy ownership is absent.
