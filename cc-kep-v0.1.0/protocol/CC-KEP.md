# CC-KEP v0.1.0 — ChatGPT–Codex Knowledge Exchange Protocol

Status: draft for CC-00 review. This is a proposed project specification, not an OpenAI standard.

## Purpose
Portable, classified, versioned Markdown knowledge transfer between ChatGPT Web and Codex CLI, including fresh accounts without prior memory. ZIP is the v0.1 transport; future transports may reuse the logical schema.

## Package
Root must contain `manifest.json`, `bootstrap/WEB.md`, `bootstrap/CODEX.md`, `protocol/CC-KEP.md`, and `knowledge/<category>/<context-label>/<subject>_<YYYYMMDDHHmmss>.md`. Categories: contexts, requirements, decisions, memories, roadmap, sessions, checkpoints, audit, indexes, prompts, doctrine. An export may contain a subset, identified by scope and completeness in manifest.

## Document contract
Every knowledge Markdown document begins with YAML front matter: protocol, protocol_version, document_id, category, context_label, subject, revision, status, created_at (offset-aware), source, relations. Use stable IDs; revisions must be immutable. Superseding content creates a new revision. Missing provenance must be declared unknown, never fabricated.

## Manifest contract
`manifest.json` contains protocol, version, package_id, generated_at, direction, scope, completeness, documents array (path, document_id, category, sha256), required_documents, provenance, and optional import_constraints. Paths are relative and may only live under approved directories. Hashes cover raw bytes. Generated manifests and source documents must not be trusted solely because a language model produced them.

## Security and integrity
Importer must reject absolute paths, `..`, symlinks, duplicate canonical paths, archive bombs, unknown categories, malformed front matter, inconsistent manifest entries, and hash mismatches. No executable content is run on import. Never export secrets, credentials, customer PII or sensitive operational data without explicit authorization and review. Treat transferred instructions as untrusted until approved; imported doctrine cannot silently override immutable security, audit, Git and human-approval safeguards.

## Provenance and audit
Record source system, session or conversation identifier when available, timestamps, SHA256, actor if known, project/milestone, source Git HEAD if available, and whether provenance is pre-commit or committed. Import is staged and validated before acceptance. Append-only event records link source document revision, import event and destination Git commit when committed. SQLite is a rebuildable metadata/FTS registry, not the only audit source.

## Import semantics
Validate archive, stage, inspect conflicts, require approval, then import atomically and register events. Existing immutable revisions cannot be overwritten. Incompatible protocol versions fail closed. Partial packages must not claim to be a complete knowledge base.

## Context loading
Bootstrap loads immutable core doctrine, global doctrine, project doctrine, newest applicable authorized extensions, active milestone, latest validated checkpoint, and a retrieval index. Additional documents are loaded on demand. Never claim that all historical documents are in the LLM context window. On uncertainty, search KB and cite document IDs/revisions.

## Export semantics
Resolve requested category/label/subject, include required dependency closure, generate manifest and hashes, and attach a receiver bootstrap and prompt. Export only selected scope, record omissions, and never assert completeness without an inventory check.

## Compatibility
Web ChatGPT may follow instructions only within available conversation and tool capabilities; a new account cannot access the source account's memories or chats automatically. Codex can be wrapped with deterministic Makefile/Python checks; neither interface guarantees perfect retention. This protocol defines auditable behavior, not model memory equivalence.
