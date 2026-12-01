# chatgpt-codex
A repository-first, knowledge-preserving Codex engineering framework **prototype**.

**Status:** Initial architecture and partial CC-01/CC-03 tooling. This is not a production-ready Codex lifecycle system. See [ARCHITECTURE.md](ARCHITECTURE.md), [master roadmap](knowledge/roadmap/MASTER_ROADMAP_20261113191800.md), and [first overlay resume prompt](prompts/OVERLAY_RESUME_20261113191800.md).

## Debian prerequisites
Python 3.10+ (stdlib SQLite FTS5), GNU Make, Git. Codex CLI optional for `make codex-start` (`npm install -g @openai/codex`).

## Quick start
```bash
make doctor
make init
make test
make kb-search QUERY='doctrine'
make kb-export CATEGORY=requirements ARCHIVE=runtime/requirements.zip
make kb-import ARCHIVE=/path/to/incoming.zip
make kb-index
make bootstrap
```
`make codex-resume` currently starts a fresh rehydrated read-only session rather than native session continuation. `make overlay-build` deliberately fails until CC-06. `make kb-index` reconciles filesystem changes into SQLite, but durable event-journal export and Git commit backfill are not yet implemented.

## Directory placement
The central repository is developed independently; distribute a copy under `<project>/chatgpt-codex/` and run `make -C chatgpt-codex ...`. The parent project's doctrine must be configured explicitly in future milestones. Do not overwrite existing project KB histories during updates.

## Protocol
CC-KEP v0.1.0 draft under `protocol/`; `prompts/WEB_BOOTSTRAP.md`, `WEB_TO_CODEX.md`, `WEB_IMPORT.md`, `CODEX_TO_WEB.md` support human-mediated knowledge exchange. The CLI exports selected categories; importer checks hashes, path safety, duplicates and conflicts. Advanced classification, full schema validation and provenance reconciliation remain planned.

## Security
Never import unknown ZIPs without review. Do not place secrets in Git or exported packages. Current importer is a prototype, not a hardened untrusted-archive service. Agent commits, pushes and production deployment remain prohibited without human approval.

## CC-PILOT-01 — portable Web/Codex bounded workflow

See `doc/validation/CC_PILOT_01_PORTABLE_WORKFLOW.md` for exact commands and limits. The project-specific pilot informed the generic helpers; no project database, credentials, source or metrics ledger is copied. Use `make kb-hydrate` after a clean clone to rebuild the ignored index without duplicating journal entries. `make candidate-context`, `candidate-start`, `candidate-export`, `overlay-build`, `overlay-verify`, `overlay-stage`, `benchmark-*` and `kb-inspect` are developer-controlled primitives. A candidate is not a canonical overlay and is never automatically applied. `make git-verify` now requires clean main equal to local origin/main plus fsck; it does not contact the remote. Native resume, full CC-KEP interoperability, secret isolation and automatic versioned context selection remain later work. Every handoff ends with NEXT actions and evidence gates.
