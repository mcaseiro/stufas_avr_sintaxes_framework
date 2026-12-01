---
protocol: CC-KEP
protocol_version: 0.1.0
document_id: STUFAS-INTEGRATION-THREE-REPOSITORY-CONTRACT
category: contexts
context_label: stufas
subject: THREE_REPOSITORY_CONTRACT
revision: 14
status: draft
created_at: "2026-12-01T09:42:00+00:00"
source: "STF-03-A canonical B2B evidence and offline transport review"
relations: [STUFAS-INTEGRATION-THREE-REPOSITORY-CONTRACT]
---

# Integration revision 14 — STF-03-A


Current active state: STF-02-B2B physical acceptance, publication and all three canonical snapshots verified. STF-03-A reference candidate delivered. One project `stufas`, three independently versioned repositories, one coordinated release set. AVR owns canonical 4BCP registry/physical safety; Core owns authenticated gateway, policy, sampling, inference, operational persistence; Web owns administration, shared schema authority, operator IHM. No direct Web-to-AVR commands or SQL proof of physical execution. Shared roadmap and integration revision byte-identical; previous revisions preserved. Read revision 2 for initial architecture and revision 3 for DBA and debug decisions; A2 does not override those design requirements, only advances acceptance state.

Protected appliance-specific static object bindings, bounded ingress and typed intentions, no request-time heap, no external pointer/address or direct state mutation. ATmega2560 has no general hardware memory isolation; prove bounds and runtime headroom. Mandatory SD last-valid-flow journal, versioned verified durable state, pending/confirmed/observed/desired/uncertain distinctions, safe boot, local deadlines, watchdog, offline recovery and reconciliation; no blind physical replay, no raw SRAM dump. Controller optional for recovery, not sole durable authority. No production deployment before physical qualification. Current serial mock profile `mock-serial-v0` only; numeric uint32 IDs on wire, uppercase 0xFFFF... display, no invented module identity. Compile-time debug flags, release-core library only.

One logical SQL authority: Web shared/web immutable SQL and sole Python runner/release lock; Core operational SQL. Exact pinned Core commit and source SHA256, global order, one ledger; no copied SQL, no active Laravel migrations, preserve historical migrations. DBA runbook with separately restricted schema/Web/Core users, exact per-table grants and negative tests, no runtime DDL or cross-owner state mutation, append-only audit, TLS/host restriction, credential rotation, no secrets. Approved enterprise Metro Windows10-inspired flat square widgets, no shadow/decorative border, accessible focus, pt_BR operator UI and English technical docs. No new DB or production apps in STF-03-A. Preserve first-party Apache-2.0 and third-party notices; unresolved public redistribution/secret review and dependency advisories are distinct gates.



## STF-02-B2B closure — 01/12/2026
Published exact canonical set:
| Module | HEAD | Tracked | Archive SHA256 |
|---|---|---:|---|
| AVR | a63c6a790bdbfb8090999f5352e7052fa7dd144c | 1000 | 0e26a6b0c564b1a86d1fa26f5f6a2fb4d6a3ecb66c8c1729fa9e1c5bb2b72da2 |
| Core | 948afc11ce997b3ef7233e1d022242034e8ad623 | 237 | 1317d262274cf697e7b08bfe74979f8b2b98a1d68e0fbf5eda89832c1f97332b |
| Web | 77acf5d60b2d63c19502f2bcfecfe6f7b63b1e27 | 3102 | c17a510e94334f8d381515c9a2796b18abc9312300dc871026fd344ffa0ba475 |
B2B 110/77/77 tests, 62 docs/events each, physical 3/3 `STUFAS-WM1 1E96 1E27 0080 0B2F 1`, 7830 painted/7719 unchanged/111 suffix span, 182 deepest observed changed-byte distance +291 static=473, experimental 2KiB objective passed; not a global bound, no real peripheral or production control. 32/32 normal serial exact comparisons, final all simulated OFF, B1 restored. Failed empty port (0s), empty scored report after successful flash (78.39s), successful bench 94.84s preserved. Local acceptance 18.29s, stage 3.49s, publication 7.01s, verify 7.76s, snapshot 6.24s. Core9/Web63 historical dependency advisories unresolved. Original two logical ZIPs SHA256 evidence cd966b87656492a4198f6f0fde6584fbe2560db769e1153b80c03932e9362927, repos 9010592987bdad3b2c4d9408e3af0c614f8d32e6e36567445d75ecb0b5d9a73c. Pair 2e12cab56e89d33b2554698e4acc235702abc66d9c418257ea66941cf3a87c2b. Actual multipart reconstruction 0.622419s, exact original digests verified. Prior source gate closed; no independent remote fetch here.

## STF-03-A
# STF-03-A transport envelope, offline architecture reference — 01/12/2026

Status: proposed version 1, implemented and tested as a Python standard-library oracle only. No production cryptographic implementation, UART/TCP access, key exchange, real module identity, physical effect, SQL, SD or firmware change. B1 mock remains a separate isolated bench protocol; never auto-detect/fallback to it on a production port.

## Frame and trust boundary

All integers unsigned big endian. Header is exactly 64 bytes: magic `STF3` (4), version 1 (1), kind request 1 or response 2 (1), flags zero (2), reserved zero (2), body length (2), sequence (4), opaque nonzero provisioned session identifier (16), exact registry SHA-256 (32). Body follows unchanged: existing 4BCP request 1..220 bytes or existing response 1..1024 bytes. Full 32-byte HMAC-SHA-256 tag follows; authenticate `STUFAS/transport/v1` followed by NUL and the complete header and body with the 32-byte session key. The kind binds direction. Frame limits 316 request / 1120 response bytes. HMAC integrity/authentication is not encryption. The fixture key is public and must never be used outside tests. The Python oracle buffers bounded frames, but Python memory usage does not represent AVR SRAM. On AVR use streaming HMAC with bounded request body and incremental serialization; do not allocate a 1120-byte response buffer. A full response length must be determined from the frozen snapshot before its authenticated header is emitted. Production RAM/flash/CPU/time measurements and crypto review required before hardware adoption.

## Sessions and failures

An offline reference assumes a fresh independently provisioned nonzero session ID and unique secret 32-byte session key, bound to the actual controller, module, direction/roles, registry and authorization policy by a future authenticated establishment protocol. No key exchange or provisioning is implemented; this assumption is a hard blocker to deployment, not a claim of secure authentication across resets. Require cryptographic randomness, secure key storage, authenticated negotiation/identity binding and anti-replay across reconnects/resets, key rotation/revocation and isolation from old sessions. Do not store long-term keys in source, logs, serial traces or SD plaintext. TCP upstream should use a reviewed TLS configuration where feasible; this reference does not provide confidentiality. Transport authentication is not command authorization. After authentication and sequence checks, validate typed 4BCP intent, role, target binding, operational safety and durable journal requirements before any effect. The current reference deliberately accepts opaque authenticated malformed payloads at the framing layer and never dispatches them.

Exact sequence 1..2^32-1, one outstanding request, response echoes sequence, no pipelining, duplicates, gaps, wrap or unsolicited response. Retire exhausted sessions. No automatic retry on uncertain delivery; reconnect requires fresh authenticated session and reconciliation of desired/observed/confirmed/uncertain state. Transport sequence is not a durable operation ID; exactly-once physical effects are not promised. Core maintains bounded queue and explicit pending/uncertain state in future gateway; Web only authorized Core API projection. No failure response oracle before authentication; terminate/drop session on invalid header/tag/sequence. No scanning for magic inside untrusted frames. On serial, explicit reset/re-establish session after a fatal frame; on TCP close connection. One byte at a time incremental parser accepts fragmentation/coalescing, 500ms interbyte and 2000ms absolute frame deadlines (provisional engineering choices; not production network SLAs); tick externally even without input, monotonic time, reject backwards clock. No unbounded queues; caller processes each frame before reading another and invalidates session on disconnect or response deadline. Frame timeouts do not implement request/response transaction deadlines; those are STF-03-B work. No live network endpoints or board access in this milestone.

## Acceptance and next

Shared pinned `transport-v1.json`, `scripts/transport_reference.py`, `scripts/transport_check.py`; identical tests in all three modules. Known public fixture derived via explicit byte concatenation, fragmented/all-prefix, byte mutation, direction/key/session mismatch, size/deadline, coalescing, correlation, replay/exhaustion and opaque payload tests. Same Python oracle on all three is synchronization, not independent Java/PHP/C++ parity. Existing real C++/Java/PHP 4BCP checks remain independent and unchanged. STF-03-B must implement independent Java reference and AVR feasibility, authenticated establishment design, explicit response deadline/recovery and test vectors; no production activation until physical safety/SD/crypto/resource gates. Preserve original evidence and existing legacy trees.

Developer: apply, accept, stage, human commit/push, verify-published, snapshot, generate-evidence. Upload only files from printed multipart upload directory (two logical bundles, each physical attachment <40,000,000 bytes). Web: reconstruct and independently verify all evidence and three canonical source snapshots; then STF-03-B. Stop on any failure, preserve logs. No board, live network services, SQL or physical effects.
