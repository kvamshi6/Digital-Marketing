# Security

**STATUS: FOUNDATION AND RESEARCH VERTICAL SLICES IMPLEMENTED; EXTERNAL INTEGRATIONS UNAVAILABLE**

## Bootstrap Requirements

- Never commit, display, or copy credentials, API keys, passwords, OAuth tokens, or connection strings.
- Keep local secrets in ignored environment files; commit placeholder variable names only.
- Do not search for secrets or access unrelated files or directories.
- Do not publish content, spend money, authenticate external services, or make financially consequential changes without explicit human approval.
- Do not delete production data without explicit confirmation.
- Verify an integration before representing it as functional.

## Active Research safeguards

- Research routes require verified bearer authentication, workspace membership, product ownership, and product-scoped artifact lookup.
- Research claims and sources are validated before persistence. An external source requires a URL and retrieval timestamp, and an external claim must link to a normalized external source. AI-derived product-context analysis is explicitly labeled and is not presented as externally verified research.
- Research approval is server-enforced for a different workspace owner or admin. Approval accepts an internal artifact only; it does not verify every claim, publish content, contact a source, or authorize an external action.

## Repository Safeguards

`.gitignore` excludes environment files, common credential artifacts, local databases, logs, build outputs, caches, IDE state, and generated temporary files.
