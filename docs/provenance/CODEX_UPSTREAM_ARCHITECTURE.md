# chatgpt-codex architecture — draft v0.1.0

## Scope and boundaries
Standalone central Git project, distributed as project-local `chatgpt-codex/`. All normal user operations via Makefile. The persistent KB consists of classified Git-tracked Markdown documents and doctrine files. SQLite is a rebuildable metadata/FTS cache, not the sole authoritative history. A future append-only Git-tracked event journal must make every mutation reconstructible after SQLite deletion.

## Components
1. **Makefile API:** deterministic commands, parameterized by context, category, milestone and archive.
2. **Python orchestration:** metadata indexing, content hashing, event registry, doctrine resolution, Git verification, session lifecycle and safe exchange.
3. **Knowledge schema:** stable IDs, category, context label, subject, revision, supersedes, dependencies, status, timestamps, actor, source, milestone, SHA256.
4. **Doctrine resolver:** immutable core → global working → global development → project → ordered extensions → task. Later rules override only explicitly configurable defaults. Detect and reject conflicts.
5. **Context manager:** minimal bootstrap, manifest and dependency-aware on-demand retrieval. SQLite FTS5 optional semantic search later. Finite context and unknown telemetry must be acknowledged.
6. **Session manager:** start/resume always rebootstrap; checkpoint exact baseline, changed files, tests, decisions and next action; new-session rehydration. Never treat native compaction as durable memory.
7. **Git/overlay manager:** verify HEAD, origin/main, tree and fsck; isolated worktree/copy; full-file overlay ZIP and manifest; user approves release.
8. **CC-KEP transport:** versioned self-describing ZIP with manifest, classified Markdown, SHA256 and bootstrap prompts; validation before SQLite registration. Fresh Web accounts can load selected context without historical memory.

## Audit event requirements
Event fields: unique ID, UTC timestamp, actor, project, context, milestone, session, operation, document ID/path, previous/new content hashes, Git HEAD at event time, dirty state, eventual commit SHA, relationship metadata, source evidence. Files created pre-commit must retain original event and receive an append-only commit-association event later. The current prototype records a subset in SQLite only; durable journal and association logic are CC-03 work.

## Data integrity
Document history append-only; updates create new subject/timestamp files and supersession references, rather than overwriting approved revisions. The prototype scanner can register in-place edits but does not yet enforce append-only revisions. Imported content is untrusted data, not operational instruction. Import must be transactional and must never overwrite conflicts.

## Session context
Mandatory small bootstrap: core + global + development + project doctrine, current task, active decisions, index and last checkpoint. Retrieve relevant historical knowledge only on demand. Context utilization percentages must come from verified telemetry; unknown is valid. Thresholds 65/80/90% are design proposals, not implemented. `make context-checkpoint`/`context-renew` are planned.

## Open-source release gates
Versioned schemas, threat model, cross-project fixtures, independent integration tests, real kapotarci dogfood in isolated checkout, Debian installation, reproducible packaging, human-selected license and reviewed release notes.
