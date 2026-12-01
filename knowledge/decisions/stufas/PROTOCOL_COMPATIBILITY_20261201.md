---
protocol: CC-KEP
protocol_version: 0.1.0
document_id: STUFAS-AVR-PROTOCOL_COMPATIBILITY
category: decisions
context_label: stufas
subject: PROTOCOL_COMPATIBILITY
revision: 1
status: draft
created_at: "2026-12-01T06:00:43.220322+00:00"
source: "STF-01-B reviewed canonical STF-01-A snapshots and offline differential compatibility"
relations: [STUFAS-INTEGRATION-THREE-REPOSITORY-CONTRACT]
---

# STF-01-B compatibility decision

AVR owns `protocol/4bcp/compatibility.json` (SHA256 `b75d41db037cc855b3e894dad7de00ef94ea29b3d3b7e0f5f599df0f73ab191e`), a new immutable fixture bundle. Core/Web carry identical hash-pinned copies. STF-01-A registry, grammar and vectors unchanged. Existing `make protocol-check` remains mandatory; `make protocol-compatibility` runs new language-specific offline checks. No change to wire IDs, units or framing. No new supported commands or physical device capabilities.

C++ uses the actual accepted decoder, mock appliance and frame assembler in host-only ASan/UBSan adapters. Java `BoundedDecoder` independently implements the strict byte grammar, maximum 220 bytes, unsigned long IDs, 1..3 unique operations, complete validation, immutable typed result and no operations on failure. `MockFrameReader` owns a fixed 220-byte buffer, 500ms modulo-uint32 timeout, invalid-length discard-until-idle, abort and resync. No serial/network I/O, concurrent callback/reentrant use or real gateway. Frame success is a typed intent, not confirmation of physical effects. No new heap claims for Java or host test harness. C++ production objects and compiled evidence unchanged.

33 existing golden decoder cases (9 positive, 24 negative) independently verified by C++/Java. 12648 deterministic differential executions (not necessarily unique): all proper prefixes of valid packets, three XOR masks per byte, every alternative byte at each position of selected on_uint8 SET, 2048 SHA256-derived inputs. Expected result digest `dfbea1c136315c3f64e222979081dec6a2b1834898f518d41597d7cba64165d2` is derived from actual accepted C++ outcomes; parity, not an independent correctness proof. 43 framing scenarios including 31 valid-length golden packets plus 12 authored scenarios; 58 exact step-bound events. Scenario reset markers prevent cross-scenario event ambiguity. C++ exact JSON output compared to independently specified fixture responses; Java exact typed decode outcomes and event order. Coalescing in offline harness not permission for physical pipelining. 500ms boundaries, uint32 wrap, mock expiry, malformed state preservation, discard, abort and recovery exercised. No actual hardware access or target build.

PHP `MockResponse` validates exact compact raw JSON, one LF-terminated line <=1024 bytes including LF, depth 8, no duplicate keys/escapes/whitespace/CRLF or noncanonical number spellings (lossless JSON re-encode comparison); permits reordered object fields if compact. Requires exact field sets and types, profile mock-serial-v0, durable false, exactly four distinct known synthetic sensor readings with exact expected values and three distinct simulated actuator IDs, boolean state, duration 0..600000, nonzero when on. Error response exact three keys and integer 1..7. Reject all unknown fields, module ID, invalid counts, types and identities. Hex display only after validation, raw unsigned numeric IDs unchanged. These are intentionally narrow host-consumer decisions, not production JSON grammar or future variable telemetry constraints. 100 fixtures: 66 accepted / 34 rejected, including all 58 expected AVR output lines. The PHP test consumes fixture copies independently, not a running serial device. No Web-to-AVR transport.

No real-time claim: synchronous UART/foreground expiry limitations remain open until bounded scheduling/physical qualification. No production authentication/replay, actual transport or SD implementation. No historical build reproduction, no runtime watermark yet, no deployment, no database execution. Java/PHP CLI tool versions are witness tools only. Direct Web-authored delivery, no actual Codex CLI execution. Initial successful compatibility run 3.00/2.30/1.16s; final after explicit scenario-boundary addition 2.41/1.64/0.89s make wrapper elapsed. Infrastructure suites 86/63/63 (6.518/6.342/6.063s reported tests, concurrent wrappers 7.74/7.52/7.19s). Original protocol-check 1.50/1.54/0.75s; native 2.24s; A2 replay 0.92s. Total Web preparation/review/publication time not comprehensively measured; actual Codex execution inapplicable. Local STF-01-B acceptance pending.
