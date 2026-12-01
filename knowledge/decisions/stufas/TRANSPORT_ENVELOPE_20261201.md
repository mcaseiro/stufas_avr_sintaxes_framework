---
protocol: CC-KEP
protocol_version: 0.1.0
document_id: STUFAS-AVR-TRANSPORT_ENVELOPE
category: decisions
context_label: stufas
subject: TRANSPORT_ENVELOPE
revision: 1
status: draft
created_at: "2026-12-01T09:42:00+00:00"
source: "STF-03-A canonical B2B evidence and offline transport review"
relations: [STUFAS-INTEGRATION-THREE-REPOSITORY-CONTRACT]
---

# STF-03-A transport envelope, offline architecture reference — 01/12/2026

Status: proposed version 1, implemented and tested as a Python standard-library oracle only. No production cryptographic implementation, UART/TCP access, key exchange, real module identity, physical effect, SQL, SD or firmware change. B1 mock remains a separate isolated bench protocol; never auto-detect/fallback to it on a production port.

## Frame and trust boundary

All integers unsigned big endian. Header is exactly 64 bytes: magic `STF3` (4), version 1 (1), kind request 1 or response 2 (1), flags zero (2), reserved zero (2), body length (2), sequence (4), opaque nonzero provisioned session identifier (16), exact registry SHA-256 (32). Body follows unchanged: existing 4BCP request 1..220 bytes or existing response 1..1024 bytes. Full 32-byte HMAC-SHA-256 tag follows; authenticate `STUFAS/transport/v1` followed by NUL and the complete header and body with the 32-byte session key. The kind binds direction. Frame limits 316 request / 1120 response bytes. HMAC integrity/authentication is not encryption. The fixture key is public and must never be used outside tests. The Python oracle buffers bounded frames, but Python memory usage does not represent AVR SRAM. On AVR use streaming HMAC with bounded request body and incremental serialization; do not allocate a 1120-byte response buffer. A full response length must be determined from the frozen snapshot before its authenticated header is emitted. Production RAM/flash/CPU/time measurements and crypto review required before hardware adoption.

## Sessions and failures

An offline reference assumes a fresh independently provisioned nonzero session ID and unique secret 32-byte session key, bound to the actual controller, module, direction/roles, registry and authorization policy by a future authenticated establishment protocol. No key exchange or provisioning is implemented; this assumption is a hard blocker to deployment, not a claim of secure authentication across resets. Require cryptographic randomness, secure key storage, authenticated negotiation/identity binding and anti-replay across reconnects/resets, key rotation/revocation and isolation from old sessions. Do not store long-term keys in source, logs, serial traces or SD plaintext. TCP upstream should use a reviewed TLS configuration where feasible; this reference does not provide confidentiality. Transport authentication is not command authorization. After authentication and sequence checks, validate typed 4BCP intent, role, target binding, operational safety and durable journal requirements before any effect. The current reference deliberately accepts opaque authenticated malformed payloads at the framing layer and never dispatches them.

Exact sequence 1..2^32-1, one outstanding request, response echoes sequence, no pipelining, duplicates, gaps, wrap or unsolicited response. Retire exhausted sessions. No automatic retry on uncertain delivery; reconnect requires fresh authenticated session and reconciliation of desired/observed/confirmed/uncertain state. Transport sequence is not a durable operation ID; exactly-once physical effects are not promised. Core maintains bounded queue and explicit pending/uncertain state in future gateway; Web only authorized Core API projection. No failure response oracle before authentication; terminate/drop session on invalid header/tag/sequence. No scanning for magic inside untrusted frames. On serial, explicit reset/re-establish session after a fatal frame; on TCP close connection. One byte at a time incremental parser accepts fragmentation/coalescing, 500ms interbyte and 2000ms absolute frame deadlines (provisional engineering choices; not production network SLAs); tick externally even without input, monotonic time, reject backwards clock. No unbounded queues; caller processes each frame before reading another and invalidates session on disconnect or response deadline. Frame timeouts do not implement request/response transaction deadlines; those are STF-03-B work. No live network endpoints or board access in this milestone.

## Acceptance and next

Shared pinned `transport-v1.json`, `scripts/transport_reference.py`, `scripts/transport_check.py`; identical tests in all three modules. Known public fixture derived via explicit byte concatenation, fragmented/all-prefix, byte mutation, direction/key/session mismatch, size/deadline, coalescing, correlation, replay/exhaustion and opaque payload tests. Same Python oracle on all three is synchronization, not independent Java/PHP/C++ parity. Existing real C++/Java/PHP 4BCP checks remain independent and unchanged. STF-03-B must implement independent Java reference and AVR feasibility, authenticated establishment design, explicit response deadline/recovery and test vectors; no production activation until physical safety/SD/crypto/resource gates. Preserve original evidence and existing legacy trees.
