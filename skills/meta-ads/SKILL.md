---
name: meta-ads
description: "Create a Meta Ads campaign draft and approval packet without accessing accounts, uploading data, or spending money."
---

# Meta Ads

Use for a policy-aware, measurement-ready Meta campaign proposal. It does not create campaigns, audiences, pixels, Conversions API events, or spend.

Read the shared [operating contract](../_shared/references/operating-contract.md), [artifact schema](../_shared/references/artifact-schema.md), and paid-media rules in [source guidance](../_shared/references/source-guidance.md).

## Inputs

Require tenant/brand, account owner, objective, offer, geography, audience rationale, budget ceiling, duration, creative/copy version, landing page, conversion event, consent/privacy status, and regulated-category constraints.

## Deliverable

Produce a draft campaign structure, optimization event, audience hypotheses/exclusions, placements, creative matrix, budget and pacing proposal, measurement/deduplication requirements, policy/privacy preflight, and explicit approval packet. Keep targeting assumptions and sensitive-category risks visible.

## Tool boundary and validation

Do not log in, create/edit/pause campaigns, upload audiences, configure Pixel/CAPI, or spend money. Validate objective-to-event alignment, landing-page readiness, consent basis, claimed audience eligibility, budget ceiling, policy review, and pause/rollback criteria. Stop for missing owner approval, privacy review, or account authorization.
