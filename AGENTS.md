# Agent Instructions

## Codebase Map

Use the [`codebase-map`](.agents/skills/codebase-map/SKILL.md) skill to read, understand, and update this repository's persistent architecture map inside `docs/codebase-map/`.

### Reading the Repository

- When onboarding, answering architectural questions, or planning changes, start by reading `docs/codebase-map/INDEX.md` and the relevant documents (`01-tldr.md`, `02-system-architecture.md`, `03-dependency-graph.md`, `04-data-flows/`, `05-the-spine.md`, etc.) instead of rescanning the entire repository from scratch.
- If `docs/codebase-map/` does not exist yet, run `codebase-map init` before relying on it.
- Verify any critical assumption against the actual source implementation (implementation is the source of truth over docs).

### Updating the Repository Map

- After meaningful architectural, structural, or data-flow changes, update `docs/codebase-map/` using the `codebase-map` skill (`codebase-map update`).
- Follow the skill's rules:
  - `codebase-map init` — Build the complete map from scratch when `docs/codebase-map/` does not exist.
  - `codebase-map update` — Diff against the recorded commit in `docs/codebase-map/INDEX.md`, re-inspect only affected areas, preserve accurate content, and refresh `INDEX.md`.
  - `codebase-map explain <topic>` — Document a specific feature, domain, or module.
  - `codebase-map trace <flow>` — Trace a single user-facing flow end to end.
  - `codebase-map check` — Read-only check to report drift against the repository.
- Only create or modify files inside `docs/codebase-map/` when running `codebase-map`; do not modify application code.
