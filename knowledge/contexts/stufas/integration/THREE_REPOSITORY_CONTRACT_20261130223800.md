---
protocol: CC-KEP
protocol_version: 0.1.0
document_id: STUFAS-INTEGRATION-THREE-REPOSITORY-CONTRACT
category: contexts
context_label: stufas
subject: THREE_REPOSITORY_CONTRACT
revision: 1
status: draft
created_at: "2026-11-30T23:36:19-03:00"
source: "author observations and archived source review; initial import precommit"
relations: [STUFAS-INTEGRATION-THREE-REPOSITORY-CONTRACT]
---

# Integration contracts — historical evidence and planned boundaries

Identical initial contract in all three repositories. Authority for changes is a reviewed cross-repository ADR; canonical protocol files will live in AVR after STF-01, consumed by pinned revision and hash in Core/Web. Until then all fields below are design, not implemented promises. Compare hashes of this integration document across all three packages. Each future change records protocol version, upstream accepted commit, fixture digest, supported versions, migration/rollback and release order.

## 4BCP / historical registry
Source: AVR `legacy/lib/sintaxes-lib/defines/{commands_map.h,devices.h}` and Web `legacy/app/Vger4BCPmap.php`, `legacy/database/seeds/Vger4BCP{,Type}TableSeeder.php`; Java `VgerModule` uses `_4BCP_UUID` long. Numeric IDs uint32 (4 bytes, not eight bytes); MessagePack CE + four big-endian bytes. Legacy command `FFFF0001`, args flag `FFFF0002`, execute `FFFF0013`, GET_STATE `FFFF0020`, GET_DATA `FFFF0021`, GET_PROCESS_FLOW `FFFF0022`, SET_ACTUATOR `FFFF0801`; arg IDs `FFFFF001..FFFFF008`. DHT `FFFF1001..1003`, BME `FFFF1005..1006`, DN20 `FFFF2001..2004`, module IDs in PHP `FFFF3001..3003`, `FFFF3011`. Preserve original spellings. Web type seed additionally reserves `FFFF4001..4FFF` flags, but historical control flags are in `FFFF0xxx`; BME IDs and control flags present in PHP map but missing from DB value seeder; module IDs not in AVR devices header. Reconcile rather than silently renumber. Distinguish logical device ID and module-instance ID across installation; ensure uniqueness within scope. SQL unsignedInteger, Java long with range checks, JSON unsigned decimal or canonical hex representation to be specified. Never interpret ID as pointer.

Legacy GET_DATA vector (reconstructed, not captured): `82 CE FF FF 00 01 CE FF FF 00 21 CE FF FF 00 13 C3`. Historical SET grammar numeric device key -> nested args map -> final execute=true; duration type/unit contradiction in comments and parser must be resolved before actuation. Legacy raw TCP binary request / HTTP-like JSON response; `available()` is not frame length. Proposed versioned framing with length/limits, explicit timeout, request identity, bounded decoder and registry digest/compatibility negotiation. Security profile TBD; no implicit trust in TCP, serial or registry hash. Strict grammar, reject any invalid complete request before effect. Golden positive/negative tests in all languages; no protocol version claim yet.

## Core <-> Web
Historical Java `ModulesHandler`/`RESTClient` calls `/api/getActiveModules` and `/api/getMockModuleSampling/{module_name}`; Web routes expose `storeSampling`, `storeRuleEvent`, `getSampling/{id}`, `getLastSensorEvent/{sensor_uuid}`, `getModuleId/{module_name}`, `getSensorId/{sensor_uuid}`, `getSensorByUUID/{sensor_uuid}`, `getActuatorByUUID/{actuator_uuid}`, `testSockets`. Web `app/Http/Controllers/Sintechs/APIController.php` declares namespace `App\Http\Controllers\Vger` while path uses `Sintechs` (PSR-4 mismatch; verify on Linux); historical socket test is not safe production API. `getMockModuleSampling` uses generated values, not actual devices. `storeSampling` stores module sample and sensor/actuator records and creates alerts on state changes; last-sample lookup is global, writes lack demonstrated transaction and ownership checks; HTTP status semantics inconsistent. Treat historic API as reference, not authenticated operational contract. No call to actual endpoints.

New contract (design): Web is persistence/operator system, Core is authenticated gateway; versioned service API, role/installation scopes, request correlation, idempotency, typed device/module identity, measurement units/quality, source time & reception time, boot/sequence, sampling round, stale/offline state, explicit error codes, actual versus desired actuator status, journal generation and recovery reason. Core publishes normalized telemetry, rule decision and command lifecycle; Web submits authorized intentions, never raw binary/pointers/GPIO. Core validates policy, resolves device capabilities, dispatches, reconciles result; AVR retains safety and local durable state. Web shows pending/uncertain/failure distinctly from verified state. No direct web access to serial/TCP actuators, no shared mutable database contract bypassing service API. Design authentication, TLS/network isolation, timeout, retry/idempotency and offline semantics before code.

## Cross-repo integration acceptance
- Shared golden 4BCP vectors with expected parse/dispatch/error, version/hash parity, no duplicate/replay effects and max memory bounds.
- Mock AVR and Web fixtures; Core deterministic pseudo-clock rule tests and actual clock lifecycle tests; missing/stale/duplicate/out-of-order samples; fail closed on uncertain state.
- Web authorized/unauthorized actions and UI visibility, immutable audit and normalized SQL constraints, browser/mobile verification and API integration tests; no direct production command.
- Three accepted clean Git commits + dependency locks + protocol/registry digest + fixture hashes + environment + measured test results + limitations in compatibility record. Gate release until compatibility matrix agreed; independent local acceptance; user authorization before any real device operation.

## Initial compatibility record
AVR / Core / Web legacy ZIP SHA-256 recorded in each local provenance document; historical Git HEAD unknown. New initial-import commits and protocol profile versions: pending developer publication. No end-to-end compatibility verified. Initial document copied identically; no deployment or production API contact.
