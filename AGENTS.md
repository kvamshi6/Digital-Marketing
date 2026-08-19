# Digital Growth OS Engineering Rules

Before any material work, read `docs/MASTER_DIRECTIVE.md` and follow the canonical master autonomous build directive it identifies, then reconcile it with the authoritative current sections of the project documentation.

1. Treat this as a production-oriented, long-term project.
2. Never hard-code, expose, copy, or commit secrets, credentials, tokens, API keys, or connection strings.
3. Work only within this project unless a task explicitly requires a system-level change.
4. Inspect existing code and documentation before changing them.
5. Prefer modular, maintainable architecture with clear boundaries.
6. Avoid unnecessary dependencies and document why a new dependency is needed.
7. Write focused tests for implemented functionality.
8. Run relevant tests after meaningful changes and report results accurately.
9. Update documentation whenever architecture, behavior, setup, or operational assumptions change.
10. Never claim an integration works unless it has been tested in the relevant environment.
11. Never spend money, publish external content, or contact external systems automatically.
12. Financially consequential actions require explicit human approval.
13. Never delete production data without explicit confirmation.
14. Maintain backward compatibility where practical; document intentional breaking changes.
15. Prefer small, validated changes over broad rewrites.
16. Keep project state documented so a future Codex session can resume safely.
17. Do not present fake, mocked, or incomplete implementations as production-ready.
18. Do not proceed beyond an approved milestone without instruction.
19. Before committing, inspect Git status and staged files for secrets, large temporary files, and unrelated changes.
20. Do not create Git remotes, repositories, commits, or pushes unless explicitly instructed.
