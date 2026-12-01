---
protocol: CC-KEP
protocol_version: 0.1.0
document_id: STUFAS-INTEGRATION-THREE-REPOSITORY-CONTRACT
category: contexts
context_label: stufas
subject: THREE_REPOSITORY_CONTRACT
revision: 7
status: draft
created_at: "2026-12-01T06:00:43.220322+00:00"
source: "STF-01-B reviewed canonical STF-01-A snapshots and offline differential compatibility"
relations: [STUFAS-INTEGRATION-THREE-REPOSITORY-CONTRACT]
---



# Integration revision 7 — STF-01-B

Current active state: STF-01-A accepted/published; STF-01-B delivered pending local acceptance. One project `stufas`, three independently versioned repositories, one coordinated release set. AVR owns canonical 4BCP registry/physical safety; Core owns authenticated gateway, policy, sampling, inference, operational persistence; Web owns administration, shared schema authority, operator IHM. No direct Web-to-AVR commands or SQL proof of physical execution. Shared roadmap and integration revision byte-identical; previous revisions preserved. Read revision 2 for initial architecture and revision 3 for DBA and debug decisions; A2 does not override those design requirements, only advances acceptance state.

Protected appliance-specific static object bindings, bounded ingress and typed intentions, no request-time heap, no external pointer/address or direct state mutation. ATmega2560 has no general hardware memory isolation; prove bounds and runtime headroom. Mandatory SD last-valid-flow journal, versioned verified durable state, pending/confirmed/observed/desired/uncertain distinctions, safe boot, local deadlines, watchdog, offline recovery and reconciliation; no blind physical replay, no raw SRAM dump. Controller optional for recovery, not sole durable authority. No production deployment before physical qualification. Current serial mock profile `mock-serial-v0` only; numeric uint32 IDs on wire, uppercase 0xFFFF... display, no invented module identity. Compile-time debug flags, release-core library only.

One logical SQL authority: Web shared/web immutable SQL and sole Python runner/release lock; Core operational SQL. Exact pinned Core commit and source SHA256, global order, one ledger; no copied SQL, no active Laravel migrations, preserve historical migrations. DBA runbook with separately restricted schema/Web/Core users, exact per-table grants and negative tests, no runtime DDL or cross-owner state mutation, append-only audit, TLS/host restriction, credential rotation, no secrets. Approved enterprise Metro Windows10-inspired flat square widgets, no shadow/decorative border, accessible focus, pt_BR operator UI and English technical docs. No new DB or apps in STF-01-B. Preserve first-party Apache-2.0 and third-party notices; unresolved public redistribution/secret review and dependency advisories are distinct gates.

# STF-01-A accepted; STF-01-B delivery

01/12/2026: three uploaded source archives checked SHA-256, CRC, exact tracked bytes against committed checkout, HEAD/local origin/main equality, clean worktree, tracked inventories and fsck. Developer publication and acceptance logs confirm 80/57/57 tests (0.959/0.937/0.955 s), 37 KB documents/events each, synchronized registry/grammar/vector hashes, all three language witnesses, native sanitizer and pinned A2 replay. The existing SQLite ResourceWarning is nonblocking but remains open. No independent remote fetch. Core 9 (1 critical, 4 high, 4 moderate) and Web 63 (5 critical, 29 high, 24 moderate, 5 low) legacy advisories unresolved; no production/redistribution clearance.

| Module | Accepted HEAD | Tracked | Source ZIP SHA256 |
|---|---|---:|---|
| AVR | d65c9fbc2a4d68ac8e0e1452ed3df95acc5e6a5b | 930 | efd1b04fe9e3dad0bb90977cc0cc914cfbde61a54b16c5adb1e04ceb8eb55783 |
| Core | b321fddd48f175c9d36f1b080a01e97c2cd0a537 | 188 | 259abaa15f58b4d8ce07203b9f5c93eed5845a4b37a93a42ee927fbbb5d70635 |
| Web | 3c01e572e71e1356b4b9d121961be945fdb82d76 | 3054 | 922f653913bfd4788a48b501c7e0cd76c3684f7577a27c0bcd5a7023a36de99b |

No firmware/legacy/application/SQL changes. H01 flash 3582 B, static SRAM 262 B, reviewed decoder path 157 B including timer allowance, not measured peak or qualified global bound. Pinned A2 archive and HEX replay PASS. Physical measurement deferred to STF-02. Mandatory SD and real safety deadlines STF-04.

# STF-01-B compatibility decision

AVR owns `protocol/4bcp/compatibility.json` (SHA256 `b75d41db037cc855b3e894dad7de00ef94ea29b3d3b7e0f5f599df0f73ab191e`), a new immutable fixture bundle. Core/Web carry identical hash-pinned copies. STF-01-A registry, grammar and vectors unchanged. Existing `make protocol-check` remains mandatory; `make protocol-compatibility` runs new language-specific offline checks. No change to wire IDs, units or framing. No new supported commands or physical device capabilities.

C++ uses the actual accepted decoder, mock appliance and frame assembler in host-only ASan/UBSan adapters. Java `BoundedDecoder` independently implements the strict byte grammar, maximum 220 bytes, unsigned long IDs, 1..3 unique operations, complete validation, immutable typed result and no operations on failure. `MockFrameReader` owns a fixed 220-byte buffer, 500ms modulo-uint32 timeout, invalid-length discard-until-idle, abort and resync. No serial/network I/O, concurrent callback/reentrant use or real gateway. Frame success is a typed intent, not confirmation of physical effects. No new heap claims for Java or host test harness. C++ production objects and compiled evidence unchanged.

33 existing golden decoder cases (9 positive, 24 negative) independently verified by C++/Java. 12648 deterministic differential executions (not necessarily unique): all proper prefixes of valid packets, three XOR masks per byte, every alternative byte at each position of selected on_uint8 SET, 2048 SHA256-derived inputs. Expected result digest `dfbea1c136315c3f64e222979081dec6a2b1834898f518d41597d7cba64165d2` is derived from actual accepted C++ outcomes; parity, not an independent correctness proof. 43 framing scenarios including 31 valid-length golden packets plus 12 authored scenarios; 58 exact step-bound events. Scenario reset markers prevent cross-scenario event ambiguity. C++ exact JSON output compared to independently specified fixture responses; Java exact typed decode outcomes and event order. Coalescing in offline harness not permission for physical pipelining. 500ms boundaries, uint32 wrap, mock expiry, malformed state preservation, discard, abort and recovery exercised. No actual hardware access or target build.

PHP `MockResponse` validates exact compact raw JSON, one LF-terminated line <=1024 bytes including LF, depth 8, no duplicate keys/escapes/whitespace/CRLF or noncanonical number spellings (lossless JSON re-encode comparison); permits reordered object fields if compact. Requires exact field sets and types, profile mock-serial-v0, durable false, exactly four distinct known synthetic sensor readings with exact expected values and three distinct simulated actuator IDs, boolean state, duration 0..600000, nonzero when on. Error response exact three keys and integer 1..7. Reject all unknown fields, module ID, invalid counts, types and identities. Hex display only after validation, raw unsigned numeric IDs unchanged. These are intentionally narrow host-consumer decisions, not production JSON grammar or future variable telemetry constraints. 100 fixtures: 66 accepted / 34 rejected, including all 58 expected AVR output lines. The PHP test consumes fixture copies independently, not a running serial device. No Web-to-AVR transport.

No real-time claim: synchronous UART/foreground expiry limitations remain open until bounded scheduling/physical qualification. No production authentication/replay, actual transport or SD implementation. No historical build reproduction, no runtime watermark yet, no deployment, no database execution. Java/PHP CLI tool versions are witness tools only. Direct Web-authored delivery, no actual Codex CLI execution. Initial successful compatibility run 3.00/2.30/1.16s; final after explicit scenario-boundary addition 2.41/1.64/0.89s make wrapper elapsed. Infrastructure suites 86/63/63 (6.518/6.342/6.063s reported tests, concurrent wrappers 7.74/7.52/7.19s). Original protocol-check 1.50/1.54/0.75s; native 2.24s; A2 replay 0.92s. Total Web preparation/review/publication time not comprehensively measured; actual Codex execution inapplicable. Local STF-01-B acceptance pending.

Developer: apply all three STF-01-B reviewed overlays to exact STF-01-A bases; verify manifests, all infrastructure and original protocol-check targets, new protocol-compatibility targets, synchronized hashes, 42 KB documents/events each, AVR native and pinned A2 evidence replay. Review strict mock JSON and offline-only framing constraints, deferred safety and security gaps. Conditional on GREEN and publication review, exact stage, commit/push, verify clean main=origin/main and fsck, upload three complete Git ZIPs plus acceptance logs. Web verifies and prepares STF-02-A protected static registry and typed storage architecture, bounded scheduling and diagnostic instrumentation plan; Codex only under authorized bounded disposable-checkout policy, Web review and three synchronized overlays, developer acceptance/publication. No board upload, network, SQL, or legacy execution in STF-01-B.
