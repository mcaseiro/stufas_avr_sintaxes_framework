---
protocol: CC-KEP
protocol_version: 0.1.0
document_id: STUFAS-AVR-COORDINATED_MODULES
category: decisions
context_label: stufas
subject: COORDINATED_MODULES
revision: 1
status: draft
created_at: "2026-12-01T03:56:40.674403+00:00"
source: "2026-12-01 owner instructions and verified Git snapshots; STF-00-A1 review"
relations: [STUFAS-INTEGRATION-THREE-REPOSITORY-CONTRACT]
---

# ADR — one database authority with two source owners (proposed implementation contract)

Owner direction 01/12/2026: one shared database source of truth, Web and Core retain their own `/database` source directories; no active Laravel migrations. Decision: no fourth repository for now. Shared does not mean duplicated scripts or shared unrestricted credentials. Keep one logical database per installation, one global schema ledger and one ordered release. Choose MySQL/MariaDB exact tested versions and identifier/collation/transaction semantics before implementation. No SQL execution or new Laravel scaffold in STF-00-A1.

## Source ownership and hierarchy

Web repository:
- `database/post_up_scripts/shared/`: installation/greenhouse/zone and physical device identity, immutable reference/registry schema and cross-module contract tables as agreed.
- `database/post_up_scripts/web/`: identity/RBAC, configuration, operator requests, administration and Web-specific audit.
- `database/scripts/update.py`: sole canonical Python migration runner and common ledger implementation. Commands validate/plan/apply/verify; no Laravel migration runtime or competing Java migrator.
- `database/releases/<release>.json`: immutable release lock enumerating each SQL file exactly once, with global monotonic numeric version, owning repo, repo-relative path, SHA256, prerequisite IDs and schema-contract version. Pin exact Core commit. Web paths are relative to the reviewed release checkout; pin Web release commit in external acceptance record (avoid circular self-hash). Lock includes exact ordered file bytes; never use moving branch names as release identity.
- `database/fixtures/`: synthetic scenario definitions and explicit guarded seed entrypoint; no production records, no credentials. Shared scenario includes mock modules, devices and crop/zone identities, sample quality/state; Web accounts generated securely, Core simulated events linked by stable IDs.

Core repository:
- `database/post_up_scripts/core/`: machine state/observations, sampling rounds and normalized readings, actuator intent/result/reconciliation events, rule versions/runs/events, operational audit. No duplicate shared schema.
- `database/fixtures/`: Core-specific deterministic operational events; use shared IDs/version and same release manifest. Core does not execute DDL automatically on startup.

AVR repository owns protocol registry and local SD state schema, not SQL DDL. Publish registry artifacts and fixture hashes separately; Web/Core pin versions and consume the same IDs. No SQL server connection from AVR.

## Synchronization and execution

A schema author creates an append-only script in the owning repository and reserves next global ID through coordinated review. Use one global order (not independent per-repo versions). Shared base before dependent Core/Web scripts; future Web->Core dependency references pinned predecessor IDs. If a change needs both repos, publish additive Core/source changes first, then Web release lock referencing the exact Core commit; the external three-repo compatibility record pins final commits. A lock release may be rolled forward only by appending new scripts; old locked paths/hash/order must be unchanged. Never copy SQL files into the other repository. Runner consumes two locally supplied clean checkouts (explicit paths), verifies release manifest and commits/hash, path traversal/symlink/duplicate protections, prior ledger compatibility, dependencies and exact SHA; builds one ordered plan. Only DBA applies under dedicated credentials, explicit target/confirmation, backup and preflight. DB lock serializes migration runs. Append STARTED/APPLIED/FAILED evidence, don't silently retry ambiguous MySQL DDL (implicit commits); fail closed on unknown checksums, incomplete/dirty migration or unexpected schema. No destructive reset/seed without separate explicit isolated demo/test DB confirmation. No business runtime DDL grants. No migrations in active Laravel; historical `legacy/database/migrations` unchanged for evidence only.

## Runtime ownership

Shared entities have a single writer assigned in schema ADR (Web manages inventory; Core reads versioned authorized capabilities); Web owns users, operator intents and administrative data; Core owns telemetry, rule execution, command dispatch/results and operational audit. Distinct DB service users with table-level or procedure privileges, no direct cross-domain mutation. Authenticated service API remains control boundary: UI cannot write device state/command completion or send raw packets by writing DB tables. Command intentions submitted through Core authorization/gateway; Core may read inventory contract, Web may display authorized projections. Append-only audit domain tables plus correlation IDs. Avoid cross-service locks spanning network operations. API delivery, idempotency, transaction boundaries and consistency states explicit. SD journal remains module-local authority for last valid state and recovery evidence; DB is reconciled, not proof of actual physical output.

## Acceptance before DB-first application code

Exact release inputs, global order and checksum tests, rejected duplicate/changed/dependency-missing scripts, fresh isolated schema, repeated apply no new versions, interrupted-DDL recovery, grants tested for negative cross-owner writes, no Laravel migration table used as authority, seed DRY-RUN and isolated target guard, deterministic scenario FK/identity verification, compatible Core and Web reads. Schema, fixtures, runner, lock and tests delivered only at STF-05-DB, following approved AVR bench/protocol/safety roadmap. Public license/security review still required.

# Web IHM design requirement — enterprise flat Metro

Owner direction 01/12/2026: modern Laravel + Vite; Windows 10-inspired Metro design. Square/flat surfaces, no card shadows, no decorative widget borders, no unnecessary rounding. Use color and spacing, typographic hierarchy, visible focus outlines (accessibility exception to decorative border rule), clear status icons/text not color alone. Portuguese (Brazil) operator copy and dates dd/mm/yyyy; technical documentation English. Responsive desktop sidebar and compact mobile navigation, contrast and keyboard support. Use local SVG icons and accessible semantic HTML; no dependence on historical bundled theme.

Proposed screens: Visão geral, Estufas e zonas, Módulos, Sensores, Atuadores, Amostragens, Regras e eventos, Comandos, Recuperação/SD, Alertas, Auditoria, Administração. Dashboard tiles: modules online/offline/stale, sensor quality, pending/confirmed/uncertain commands, recent recovery, journal health, climate trends and rule decisions. Distinguish mock/synthetic versus actual, timestamp and source. Never show request sent as actual verified actuation. Read-only demo first; safe confirmation and RBAC for authorized intentions, no direct GPIO or raw 4BCP browser controls. Fixture scenario should show healthy, stale/offline, invalid and recovery-pending states; no live crop settings inferred from historical thresholds. Design acceptance with browser screenshots, mobile/keyboard and contrast checks after modern app foundation. No UI implementation now: owner requested AVR first.
