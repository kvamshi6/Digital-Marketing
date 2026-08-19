---
name: content-brief-generation
description: "Turn approved, product-scoped marketing and SEO strategy into an evidence-limited typed Content Brief."
---

# Content brief generation

Read the shared [operating contract](../_shared/references/operating-contract.md), [artifact schema](../_shared/references/artifact-schema.md), and relevant evidence guidance in [source guidance](../_shared/references/source-guidance.md).

## Purpose

Create a reviewable, typed article brief from persisted product, brand, approved marketing strategy, approved SEO strategy, and a user Content Request.

## When to use

Use inside the Content Agent after tenant, product, and upstream-approval checks succeed. Do not use it for research, publishing, or unsupported channel drafts.

## Inputs

Require workspace/product scope, product and brand context where present, approved marketing and SEO artifact IDs plus their content, and the typed request objective, topic, audience, keyword, intent, CTA, and instructions.

## Outputs

Return a typed brief with working title, audience, topic, intent, keyword themes, angle, messages, outline, brand guidance, CTA, SEO/internal-link considerations, assumptions, and factual gaps.

## Tools

Uses only the Content Agent's configured AI-provider abstraction and persisted platform context. It has no external browsing, CMS, publishing, or account tool.

## Constraints

Never invent product facts, statistics, testimonials, certifications, pricing, competitor claims, health/legal claims, or external research. Missing proof becomes a factual gap or assumption.

## Validation

Validate the typed schema, product/workspace ownership, approved upstream artifact ownership, and traceable SEO and brand propagation before persistence.

## Failure handling

Fail the task with a safe provider-unavailable, invalid-output, or provider-failed code; persist no partial Content Brief as a successful artifact.

## Tests

`backend/tests/test_content.py` proves typed brief validation, approved-context propagation, cross-product isolation, and failure handling.

## Documentation

See `docs/ARCHITECTURE.md` and `docs/DECISIONS.md` for the Content Agent boundary and approval policy.
