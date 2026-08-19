---
name: web-performance-seo
description: "Diagnose web performance and technical SEO using measured evidence, not ranking or speed guarantees."
---

# Web performance and technical SEO

Use to analyze performance, rendering, crawlability, and search-appearance implementation risks. It does not make production changes.

Read the shared [operating contract](../_shared/references/operating-contract.md), [artifact schema](../_shared/references/artifact-schema.md), and [source guidance](../_shared/references/source-guidance.md).

## Inputs

Require tenant/site scope, target pages/templates, field or lab measurements with dates, device/network context, release history, and authorized diagnostic access.

## Deliverable

Produce a draft baseline, metric-by-metric diagnosis, prioritized change backlog, expected mechanism, ownership, test method, regression guard, and rollback condition. Keep LCP, INP, CLS, accessibility, rendering, caching, image, JavaScript, and structured-data findings distinguishable.

## Tool boundary and validation

Use read-only diagnostics unless a change is separately approved. Do not claim a Core Web Vitals pass from a single lab run or promise ranking gains. Validate target metric, page/device sample, before/after evidence, and absence of regressions; mark insufficient field data as a blocker.
