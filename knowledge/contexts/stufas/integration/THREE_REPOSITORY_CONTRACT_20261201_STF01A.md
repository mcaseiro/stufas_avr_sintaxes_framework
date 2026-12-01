---
protocol: CC-KEP
protocol_version: 0.1.0
document_id: STUFAS-INTEGRATION-THREE-REPOSITORY-CONTRACT
category: contexts
context_label: stufas
subject: THREE_REPOSITORY_CONTRACT
revision: 6
status: draft
created_at: "2026-12-01T05:39:15.835748+00:00"
source: "STF-01-A reviewed canonical A2-B snapshots and historical vocabulary"
relations: [STUFAS-INTEGRATION-THREE-REPOSITORY-CONTRACT]
---


# Integration revision 6 — STF-01-A

Current active state: STF-00-A2-B accepted/published; STF-01-A delivered pending local acceptance. One project `stufas`, three independently versioned repositories, one coordinated release set. AVR owns canonical 4BCP registry/physical safety; Core owns authenticated gateway, policy, sampling, inference, operational persistence; Web owns administration, shared schema authority, operator IHM. No direct Web-to-AVR commands or SQL proof of physical execution. Shared roadmap and integration revision byte-identical; previous revisions preserved. Read revision 2 for initial architecture and revision 3 for DBA and debug decisions; A2 does not override those design requirements, only advances acceptance state.

Protected appliance-specific static object bindings, bounded ingress and typed intentions, no request-time heap, no external pointer/address or direct state mutation. ATmega2560 has no general hardware memory isolation; prove bounds and runtime headroom. Mandatory SD last-valid-flow journal, versioned verified durable state, pending/confirmed/observed/desired/uncertain distinctions, safe boot, local deadlines, watchdog, offline recovery and reconciliation; no blind physical replay, no raw SRAM dump. Controller optional for recovery, not sole durable authority. No production deployment before physical qualification. Current serial mock profile `mock-serial-v0` only; numeric uint32 IDs on wire, uppercase 0xFFFF... display, no invented module identity. Compile-time debug flags, release-core library only.

One logical SQL authority: Web shared/web immutable SQL and sole Python runner/release lock; Core operational SQL. Exact pinned Core commit and source SHA256, global order, one ledger; no copied SQL, no active Laravel migrations, preserve historical migrations. DBA runbook with separately restricted schema/Web/Core users, exact per-table grants and negative tests, no runtime DDL or cross-owner state mutation, append-only audit, TLS/host restriction, credential rotation, no secrets. Approved enterprise Metro Windows10-inspired flat square widgets, no shadow/decorative border, accessible focus, pt_BR operator UI and English technical docs. No new DB or apps in STF-01-A. Preserve first-party Apache-2.0 and third-party notices; unresolved public redistribution/secret review and dependency advisories are distinct gates.

# A2-B accepted; STF-01-A delivery

01/12/2026: verified uploaded source archive SHA/CRC, Git HEAD/local origin/main equality, clean worktree and fsck, tracked inventories. Developer reports 76/53/53 tests (0.956/0.927/0.955 s), 32 documents/events per repository, native sanitizer and exact resource evidence replay PASS. Test-fixture SQLite ResourceWarning remains nonfatal. Publication logs show unresolved Core 9 and Web 63 historical dependency advisories. Developer requested next stage after publication; scoped historical build deferral and watermark design gap carried forward, not waived. No independent remote fetch or board operation.

| Module | HEAD | Tracked | Source ZIP SHA256 |
|---|---|---:|---|
| AVR | 2127301f5773ff07f31b984baa19d55048cb2579 | 918 | 87772f3ec990a9c0ca77e131a1439c502bafca78567d10d4e7351f21f5ae7e7e |
| Core | 62f646cafc61c6147892c51a67562f500c634fcb | 176 | 6b8011cef8adb91268bdc3f3936dcd26ab8aba43d5fd765762837edbccb0e74d |
| Web | 20207fe925e8cd2b1c05f8877874a257af21b6e7 | 3042 | c0b7b49cffbed519c37cc783e0622b3f18bbb5ee404fd314b0362e7c962911fc |

Pinned previous hardware evidence: H01 HEX cb045ad40e45369c7f71a2b88a8b04e95a14f0a34dccc9df1644424522517332, A2-o53ou7qh.zip 48e675c1d4e464e63372abcd8f3b2890eb5faa91049ab6df942663ff142f1957, 3582 B flash, 262 B static SRAM, 157 B reviewed decoder path subtotal including ISR allowance, not measured peak or global bound. No firmware change in STF-01-A.

# STF-01-A decision and contract

AVR alone owns protocol/4bcp/registry.json and vectors.json. Core and Web carry exact read-only consumer copies; updates require a reviewed new revision, same hashes in three repos, no independent edits. Registry SHA256 `d57f9ce94fec0c6eb8306a9a1d2ba39aa60ab1fb8d8d0877a73ef263b083008e`; vectors SHA256 `9f643abb5333f9ec14a708db4e87d8eafe3a69f995e804676fae7959d83f89ce`. Grammar in protocol/4bcp/README.md. 28 assigned IDs preserved with historical names, 13 bench-role entries and 15 historical-only entries; module IDs do not identify actual boards. 33 decoder fixtures (9 success, 24 negative); errors 1..6 decoder, 7 transport-only. All IDs four bytes, CE + four big-endian bytes on requests; human uppercase 0xFFFF..., raw mock JSON numeric. Bench-specific on/off duration rules preserved including off nonzero and nonminimal unsigned encodings. No new IDs or active features. Exact historical flag namespace discrepancy and five missing seed entries documented; no seed execution or SQL changes. No use of signed Java int for identity; long round-trip and positive encoder witness, 64-bit PHP integer projection. Full negative Java decoder, response compatibility and framing consumer are STF-01-B; production framing/auth/replay/deadlines and mandatory SD recovery remain STF-03/04. Preserve accepted C++ firmware and all legacy sources; new C++ code is host-only test harness. No physical or deployment claims. Java/PHP witness tools are local CLI only, not selected modern application stacks. No dependency downloads, no network, no legacy application execution. Actual Codex CLI not available/executed; direct Web-authored review. Total preparation/publication duration unknown; individual test timing recorded separately in delivery.

Developer: apply all three STF-01-A reviewed overlays to exact A2-B bases, verify manifest, tests, knowledge/audit and identical registry/vector/roadmap/integration hashes; run make protocol-check in each repository (g++, JDK, 64-bit PHP CLI), AVR native and pinned A2 evidence replay. Review vocabulary/capability distinctions, bench-only units/error semantics and deferred gaps. Conditional on GREEN and publication review, exact stage, commit/push, verify clean main=origin/main/fsck, upload three complete Git snapshots. Web verifies and prepares STF-01-B independent bounded consumer decode/negative/framing and response compatibility; Codex only authorized disposable candidate; Web independent review and synchronized overlays; developer acceptance/publication. No board upload, legacy execution, SQL or services in STF-01-A.
