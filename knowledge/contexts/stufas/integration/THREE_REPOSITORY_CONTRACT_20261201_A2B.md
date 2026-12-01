---
protocol: CC-KEP
protocol_version: 0.1.0
document_id: STUFAS-INTEGRATION-THREE-REPOSITORY-CONTRACT
category: contexts
context_label: stufas
subject: THREE_REPOSITORY_CONTRACT
revision: 5
status: draft
created_at: "2026-12-01T05:20:45.397679+00:00"
source: "STF-00-A2-B reviewed developer compiler evidence and canonical snapshots"
relations: [STUFAS-INTEGRATION-THREE-REPOSITORY-CONTRACT]
---

# Integration revision 5 — STF-00-A2-B

Current active state: STF-00-A2-A accepted/published; A2-B compiled review delivered pending local acceptance. One project `stufas`, three independently versioned repositories, one coordinated release set. AVR owns canonical 4BCP registry/physical safety; Core owns authenticated gateway, policy, sampling, inference, operational persistence; Web owns administration, shared schema authority, operator IHM. No direct Web-to-AVR commands or SQL proof of physical execution. Shared roadmap and integration revision byte-identical; previous revisions preserved. Read revision 2 for initial architecture and revision 3 for DBA and debug decisions; A2 does not override those design requirements, only advances acceptance state.

Protected appliance-specific static object bindings, bounded ingress and typed intentions, no request-time heap, no external pointer/address or direct state mutation. ATmega2560 has no general hardware memory isolation; prove bounds and runtime headroom. Mandatory SD last-valid-flow journal, versioned verified durable state, pending/confirmed/observed/desired/uncertain distinctions, safe boot, local deadlines, watchdog, offline recovery and reconciliation; no blind physical replay, no raw SRAM dump. Controller optional for recovery, not sole durable authority. No production deployment before physical qualification. Current serial mock profile `mock-serial-v0` only; numeric uint32 IDs on wire, uppercase 0xFFFF... display, no invented module identity. Compile-time debug flags, release-core library only.

One logical SQL authority: Web shared/web immutable SQL and sole Python runner/release lock; Core operational SQL. Exact pinned Core commit and source SHA256, global order, one ledger; no copied SQL, no active Laravel migrations, preserve historical migrations. DBA runbook with separately restricted schema/Web/Core users, exact per-table grants and negative tests, no runtime DDL or cross-owner state mutation, append-only audit, TLS/host restriction, credential rotation, no secrets. Approved enterprise Metro Windows10-inspired flat square widgets, no shadow/decorative border, accessible focus, pt_BR operator UI and English technical docs. No new DB or apps in A2. Preserve first-party Apache-2.0 and third-party notices; unresolved public redistribution/secret review and dependency advisories are distinct gates.

# A2-A accepted; A2-B review delivery

01/12/2026: all four uploaded archives independently verified CRC/SHA, three HEAD=origin/main (local refs, no live fetch), clean worktrees, fsck and counts. Developer reports 69/53/53 tests 0.965/0.937/0.930 s, 27 documents/events per repo, native sanitizer and double build PASS. SQLite fixture ResourceWarning nonfatal.

| Module | Accepted HEAD | Files | ZIP SHA256 |
|---|---|---:|---|
| AVR | 89bb62edafd8444bfe25ca5f09c5d2c370fca806 | 910 | d5c162d616e76da51f31767a9141ee26822474391bac6a6fd6c7803a611d9e0d |
| Core | 64c99ba57f24e4966bcdb778f9ea4c47951069a7 | 170 | 6cf75e2d4eafa697100f688e1a8aa0b7301ba5c22bfc23ce65275b2ea23861a9 |
| Web | 297fc8797640846056bc4cfcd5e967ad82474fe1 | 3036 | f3e83291d05790042ec3007b7c2ff5e725ee4e7b292fc3be0b54da4a3aa89726 |

A2-o53ou7qh.zip SHA 48e675c1d4e464e63372abcd8f3b2890eb5faa91049ab6df942663ff142f1957. Two fresh local builds match accepted physical H01 HEX; same ELF, normalized disassembly identical; map paths differ. All nine collected source hashes match A2-A. 3582 flash, 262 static SRAM, release decoder object 1128 text, max .su frame 78. Reviewed decoder foreground 147 B (Reader::id tail jump reuses PC), timer conservative +10 = 157 B, not measured peak or proven global bound. No C++ or wire changes. A2-B offline evidence replay, compiled path review, watermark design; historical build gap explicitly deferred, watermark implementation/physical measurement in STF-02. Developer must accept scoped gaps before STF-01. No production waiver. Legacy GitHub warnings Core 9 (1 critical), Web 63 (5 critical); no exact advisories/clearance. Preserve old sources/locks; no legacy execution, network, DB, real devices. No actual Codex CLI invocation; direct Web review. Missing timing scopes unknown.

Developer: apply exact A2-B overlays on accepted A2-A bases, verify tests/KB/shared hashes and run make avr-evidence-review EVIDENCE=/absolute/path/A2-o53ou7qh.zip at AVR root. Accept scoped historical-build and watermark gaps, review license/secret publication gate. Conditional on GREEN exact stage, commit/push all three, verify clean HEAD=origin/main/fsck and upload three full Git snapshots. Web verifies and prepares STF-01-A formal registry/grammar/golden vectors; Codex only authorized disposable candidate; Web review/coordinated overlays; developer acceptance/publication. No upload or DB/legacy execution in A2-B.
