---
protocol: CC-KEP
protocol_version: 0.1.0
document_id: STUFAS-AVR-PROTOCOL_AUTHORITY
category: decisions
context_label: stufas
subject: PROTOCOL_AUTHORITY
revision: 1
status: draft
created_at: "2026-12-01T05:39:15.835748+00:00"
source: "STF-01-A reviewed canonical A2-B snapshots and historical vocabulary"
relations: [STUFAS-INTEGRATION-THREE-REPOSITORY-CONTRACT]
---

# STF-01-A decision and contract

AVR alone owns protocol/4bcp/registry.json and vectors.json. Core and Web carry exact read-only consumer copies; updates require a reviewed new revision, same hashes in three repos, no independent edits. Registry SHA256 `d57f9ce94fec0c6eb8306a9a1d2ba39aa60ab1fb8d8d0877a73ef263b083008e`; vectors SHA256 `9f643abb5333f9ec14a708db4e87d8eafe3a69f995e804676fae7959d83f89ce`. Grammar in protocol/4bcp/README.md. 28 assigned IDs preserved with historical names, 13 bench-role entries and 15 historical-only entries; module IDs do not identify actual boards. 33 decoder fixtures (9 success, 24 negative); errors 1..6 decoder, 7 transport-only. All IDs four bytes, CE + four big-endian bytes on requests; human uppercase 0xFFFF..., raw mock JSON numeric. Bench-specific on/off duration rules preserved including off nonzero and nonminimal unsigned encodings. No new IDs or active features. Exact historical flag namespace discrepancy and five missing seed entries documented; no seed execution or SQL changes. No use of signed Java int for identity; long round-trip and positive encoder witness, 64-bit PHP integer projection. Full negative Java decoder, response compatibility and framing consumer are STF-01-B; production framing/auth/replay/deadlines and mandatory SD recovery remain STF-03/04. Preserve accepted C++ firmware and all legacy sources; new C++ code is host-only test harness. No physical or deployment claims. Java/PHP witness tools are local CLI only, not selected modern application stacks. No dependency downloads, no network, no legacy application execution. Actual Codex CLI not available/executed; direct Web-authored review. Total preparation/publication duration unknown; individual test timing recorded separately in delivery.
