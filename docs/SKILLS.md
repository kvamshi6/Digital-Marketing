# Project-Local Skills Foundation

**Status:** 23 reusable, composable skills are maintained in this repository. The Content Agent declares its two dedicated skills; the implemented Research Agent reuses `product-research` and `competitor-research` for evidence constraints. All skills remain constrained local workflow guidance, not external integrations or authorization to operate third-party systems.

**Scope note:** This is the dedicated Digital Growth OS task. These inherited artifacts are preserved but must not be extended or integrated until an implemented workflow establishes a real reusable need.

## Location and use

**Canonical, repository-versioned location:** "A:\Digital-Growth-OS\skills\".

All Digital Growth OS skills and shared references must remain under that project-local directory and be versioned with this repository. Do not install, copy, or maintain them in a user-global Codex skill directory. Each contains:

- "SKILL.md" with a narrow purpose, defined inputs, draft output, tool boundary, validation, and failure handling;
- "agents/openai.yaml" with discoverable UI metadata and a minimal example prompt;
- a link to the shared [operating contract](../skills/_shared/references/operating-contract.md).

The shared [artifact schema](../skills/_shared/references/artifact-schema.md) requires tenant scope, evidence and assumptions, validation status, and an approval state. The shared [source guidance](../skills/_shared/references/source-guidance.md) records only the actionable, non-obvious practices grounded in primary sources.

## Inventory

| Skill | Draft artifact |
| --- | --- |
| "product-research" | Product, ICP, and market-evidence brief |
| "competitor-research" | Public-evidence alternative comparison |
| "brand-strategy" | Positioning and messaging system |
| "seo-audit" | Prioritized SEO issue register |
| "keyword-strategy" | Intent taxonomy and page-opportunity map |
| "content-strategy" | Content operating plan and editorial backlog |
| "blog-generation" | Source-aware reviewable article |
| "content-brief-generation" | Typed, evidence-limited article brief from approved product context |
| "content-draft-generation" | Structured, reviewable article draft from a typed Content Brief |
| "landing-page-creation" | Landing-page brief and draft copy |
| "website-design" | Accessible UX/UI specification |
| "website-development" | Scoped implementation and validation plan |
| "web-performance-seo" | Measured performance/technical SEO backlog |
| "creative-generation" | Concepts, Reels treatments, and production briefs |
| "social-media" | Channel-native organic social plan and drafts |
| "meta-ads" | Meta campaign draft and approval packet |
| "google-ads" | Google Ads campaign draft and approval packet |
| "analytics" | Privacy-aware measurement plan and event taxonomy |
| "conversion-optimization" | Conversion hypothesis and experiment backlog |
| "campaign-planning" | Integrated campaign charter and approval packet |
| "marketing-reporting" | Decision-ready marketing report |
| "security-review" | Scoped security and tenant-isolation risk register |
| "production-readiness" | Release/activation go-no-go approval gate |

## Non-negotiable boundaries

- All outputs are drafts. Publishing, scheduling, deployment, external account changes, customer contact, advertising spend, and financially consequential actions require explicit human approval recorded by the future owning platform.
- Skills use read-only research only when the task allows it. They do not assume an external login, ask for credentials, or store secrets.
- Any future integration is expressed as an abstraction and validation contract, never as a claimed working connection.
- Tenant and brand/product scope, evidence, assumptions, validation, risks, and approval requirement must be visible in every deliverable.

## Primary-source guidance retained

- Search and structured data: [Google Search Central](https://developers.google.com/search/docs/fundamentals/creating-helpful-content), [structured data guidance](https://developers.google.com/search/docs/appearance/structured-data/intro-structured-data), and [Core Web Vitals](https://developers.google.com/search/docs/appearance/core-web-vitals).
- Accessibility: [W3C WCAG 2.2 Quick Reference](https://www.w3.org/WAI/WCAG22/quickref/).
- Paid media and measurement: [Google Ads Policies](https://support.google.com/google-ads/answer/6008942?hl=en), [conversion measurement](https://support.google.com/google-ads/answer/1722022?hl=en), and [Meta Conversions API guidance](https://www.facebook.com/business/help/AboutConversionsAPI).
- AI safety: [OpenAI Safety best practices](https://developers.openai.com/api/docs/guides/safety-best-practices).

## Validation record

- Used the Skill Creator initializer to create the original 21 skill folders and UI metadata; added `content-brief-generation` and `content-draft-generation` with the same repository-local metadata convention when the implemented Content Agent established the reusable need.
- The supplied "quick_validate.py" was attempted for every skill but could not start because the installed Python environment lacks the "yaml" module. No package was installed to work around that environment limitation.
- A read-only fallback structural validation passed for the original 21 skills. The two Content Agent skills define required purpose, use, inputs, outputs, tools, constraints, validation, failure handling, tests, and documentation; their execution contract is covered in `backend/tests/test_content.py`.
- No application code, external integration, credential, account authentication, publication, ad spend, deployment, remote, commit, or push was created.

## Current project state

This foundation supports the future first vertical slice—product/brand creation through a draft AI-generated marketing strategy and human approval—but does not implement it. Architecture approval and Milestone 1 authorization remain required before any application development.
