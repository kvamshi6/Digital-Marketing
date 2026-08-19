---
name: seo-audit
description: "Create a prioritized, evidence-based SEO audit for an authorized site without changing production."
---

# SEO audit

Use for a read-only assessment of technical, content, and search-appearance risks. It does not implement fixes or guarantee rankings.

Read the shared [operating contract](../_shared/references/operating-contract.md), [artifact schema](../_shared/references/artifact-schema.md), and the search guidance in [source guidance](../_shared/references/source-guidance.md).

## Inputs

Require tenant/site scope, authorized URLs or exports, target market, objectives, available Search Console or analytics evidence, and crawl/access constraints.

## Deliverable

Produce a draft issue register with page/template, observed evidence, user/search impact, priority rationale, proposed owner, acceptance check, and rollback consideration. Separate crawl/indexing, internal linking, content intent, metadata, structured data, accessibility, and performance findings.

## Tool boundary and validation

Use read-only public or explicitly authorized data only; do not submit URLs, change robots/sitemaps, modify CMS settings, or deploy markup. Verify structured-data recommendations are visible and accurate on-page, and label unverified crawl or performance findings as hypotheses. Stop when access scope is unclear.
