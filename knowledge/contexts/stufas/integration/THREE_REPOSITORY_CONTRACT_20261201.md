---
protocol: CC-KEP
protocol_version: 0.1.0
document_id: STUFAS-INTEGRATION-THREE-REPOSITORY-CONTRACT
category: contexts
context_label: stufas
subject: THREE_REPOSITORY_CONTRACT
revision: 2
status: draft
created_at: "2026-12-01T03:56:40.674403+00:00"
source: "2026-12-01 owner instructions and verified Git snapshots; STF-00-A1 review"
relations: [STUFAS-INTEGRATION-THREE-REPOSITORY-CONTRACT]
---

# STUFAS initial publication compatibility record

Independently extracted 01/12/2026. ZIP CRC, exact SHA256, Git HEAD and origin/main refs, branch main, clean worktree and git fsck verified in uploaded snapshots; no live GitHub fetch performed by Web. User logs demonstrate push/fetch/0 0. All three 53-test suites rerun independently. Original publication license/security gate remains unverified (not inferred from push). No new application integration qualified.

| Module | Accepted Git HEAD | GitHub repository | Full source ZIP SHA256 |
|---|---|---|---|
| avr | `083d93c1d612e9ab4eddc89580e79cff2015c149` | `mcaseiro/stufas_avr_sintaxes_framework` | `28ac06c169467d528bb80fded8dcb4a8f33ec84bad3cdc5352a00aa66aded17a` |
| core | `a03755f57357d02b1f3fbcefe540549f047888a4` | `mcaseiro/stufas_core_java_drools` | `256c588b0b7f352e6c060a00d7bb89b10cb283b738356392f04df1415883295c` |
| web | `d2be9721ce8b7557bf6f2cfaf1c5cff17ed2e8a0` | `mcaseiro/stufas_sintaxes_web_ihm` | `f395a47e35a0af46d3c7a49b3aee30972c624be9c2dea0f990a1c46f96247b8a` |


STF-00-A1 outputs not yet committed or accepted. Mock serial v0 is a provisional bench profile, not a production 4BCP wire release. Future compatibility records must pin all three accepted commits, protocol and registry digest, SQL release lock, build/test and fixture hashes. The initial import has 871/145/3011 tracked files respectively.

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

# STF-00-A1 — bare ATmega2560 serial-only bench

New `firmware/` is a minimal GNU C++11 core plus optional bare-metal AVR mock adapter; `legacy/` stays byte-identical. This is the first bounded implementation, not a repair in place or proof of full historic integration. No Arduino, external peripherals, SD, Ethernet, bootloader change, network calls or actuator GPIO. Assumes an Arduino Mega-compatible ATmega2560, 16 MHz, USB UART0, wiring/STK500v2 bootloader. Bare MCU with different clock/programmer needs a separately reviewed upload recipe; no fuse/bootloader changes. Disconnect external equipment. Explicit device node and approval for upload/serial tests; upload replaces existing sketch. Do not use on live equipment.

## Profiles

| Target | Flags | Output |
|---|---|---|
| `make avr-native` | both 1 for native mocks, both 0 for decoder object | sanitizer-native tests + non-debug symbol gate |
| `make avr-mock` | `SERIAL_DEBUG=1`, `DEBUG_WITH_MOCK_OBJECTS=1` | ELF/map/HEX/.su, static size report, no actual sensors |
| `make avr-release-core` | both 0 | reusable static archive, decoder object and size/symbol report, not a flashable production image |

Flags correspond to true/false, compile-time. `mock.hpp` refuses compilation if either is not 1. Release excludes all mock/serial source files; native object symbol check tests lack of mock/heap symbols. Release deployment intentionally unavailable until real hardware/SD and safety architecture passes qualification. The user may build without overhead today, but there is not yet a legitimate non-debug appliance image. No hardware memory protection claims.

## Protocol and transport

Use only this provisional bench profile `mock-serial-v0`: 115200 nominal baud, 8N1, host sends binary `53 34` + two-byte big-endian payload length (1..220) + exactly that many MessagePack bytes. One outstanding request; wait for response newline before next. No pipelining on AVR UART while response is written. 500 ms inter-byte timeout for partial frames, invalid length enters discard-until-500-ms-idle. No CRC/authentication/replay protection; not the final 4BCP transport, no live use. Original TCP framing remains to be implemented in STF-03. UART parity/framing/overrun errors discard frame; wait idle before retry. Leading noise before magic ignored. Raw payload grammar: fixmap; first tuple CE `FFFF0001` -> CE command, last CE `FFFF0013` -> C3 true; no trailing bytes. GET_DATA CE `FFFF0021` only two tuples. SET_ACTUATOR CE `FFFF0801`, 1..3 unique DN20 targets `FFFF2001..3`, each fixmap2 with CE `FFFFF001` boolean and CE `FFFFF002` unsigned integer (positive fixint/CC/CD/CE); arg order may vary, target duplicate rejected. On duration 1..600000 ms, off duration 0..600000 ms, no automatic re-enable; units/limit proposed bench-only due legacy conflicting comments. GET_STATE and other historical vocabulary intentionally unsupported. Full parse before mock mutation, no generic heap or pointer from wire. Intent clears on parse failure. Private mock states expire via unsigned elapsed time; no durable journal. Response is streamed newline JSON with `profile`, `ok`, `durable:false` on success, 4 deterministic sensor readings (centi-C, centi-percent), 3 actuator IDs and simulated states. No claim of historical JSON response compatibility. Errors `1` length, `2` grammar, `3` unsupported, `4` device, `5` duplicate, `6` range, `7` timeout. Example GET payload `82 CE FF FF 00 01 CE FF FF 00 21 CE FF FF 00 13 C3` (17 bytes), prepend `53 34 00 11`. Sensor IDs from legacy headers; fixed readings test negative temp and 100% humidity without `dtostrf` overflow.


## Integration authority and sequencing
Historical registry/REST findings remain in revision 1. This revision supplements them; old numeric IDs are preserved, no production wire compatibility claim. Core owns policy, authenticated gateway, operational events/state tables; Web owns admin, shared schema/runner/release lock and operator IHM; AVR owns protocol and physical safety, mandatory SD journal. Core/Web must not treat mock data as live. No live output before STF-04 safety, storage and qualification. Current overlays deliberately carry code only in AVR, synchronized docs/KB in all three. Next release compatibility pinned after all three snapshots are verified.
