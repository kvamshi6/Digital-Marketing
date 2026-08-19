---
name: content-draft-generation
description: "Generate a structured, evidence-limited article draft from a typed Content Brief for human review."
---

# Content draft generation

Read the shared [operating contract](../_shared/references/operating-contract.md), [artifact schema](../_shared/references/artifact-schema.md), and relevant evidence guidance in [source guidance](../_shared/references/source-guidance.md).

## Purpose

Produce a readable, structured draft and metadata from a validated Content Brief while preserving provenance and keeping publication out of scope.

## When to use

Use immediately after a valid Content Brief is generated in the same authorized Content Agent task.

## Inputs

Require the typed Content Brief, the same isolated product/brand/strategy/SEO context, and the source Content Request.

## Outputs

Return a typed draft with title, summary, body, headed sections, CTA, and typed metadata. The persisted draft links to its request, brief, upstream artifacts, task, revision, and provider.

## Tools

Uses only the configured provider abstraction. It must not call a CMS, publish, send communications, or obtain external facts.

## Constraints

Generated prose may express only supported product context or clearly framed editorial guidance. It must not assert unsupported statistics, research findings, testimonials, certifications, awards, pricing, market claims, medical/legal claims, or competitor facts.

## Validation

Validate the draft schema, metadata, explicit safety checks, and tenant/product provenance before writing the draft.

## Failure handling

Return a safe failed task for provider unavailability, invalid structured output, unsafe claims, or provider exceptions. Do not approve, publish, or overwrite historical drafts.

## Tests

`backend/tests/test_content.py` covers schema validation, safety rejection, persistence, approval/rejection, and content portability.

## Documentation

See `docs/ARCHITECTURE.md` and `docs/DECISIONS.md`; external publishing remains a separate future capability.
