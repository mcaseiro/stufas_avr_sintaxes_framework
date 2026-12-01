---
protocol: CC-KEP
protocol_version: 0.1.0
document_id: STUFAS-AVR-RESOURCE_QUALIFICATION
category: decisions
context_label: stufas
subject: RESOURCE_QUALIFICATION
revision: 1
status: draft
created_at: "2026-12-01T04:57:04.746789+00:00"
source: "STF-00-A2-A accepted H01 snapshots and resource evidence plan"
relations: [STUFAS-INTEGRATION-THREE-REPOSITORY-CONTRACT]
---

# A2-A decision
Preserve accepted MCU code, add offline repeat-build evidence; no measured peak claim. Historical build only with reviewed offline pins. Security warnings tracked separately; no legacy execution or deployment. A2-B actual evidence review required.
Developer: apply A2-A coordinated overlays, verify exact paths, tests/KB and shared hashes, run `make avr-native` and `make avr-resource-report` from AVR root (no USB or network), retain evidence ZIP and log. Review H01 comparison; stop on mismatch, missing evidence or failed gate. After all pass and publication review, exact stage/commit/push all three, verify clean HEAD=origin/main and upload three canonical snapshots plus resource evidence ZIP. Web: verify and analyze A2-A evidence, prepare reviewed A2-B bounded task and source-bound external evidence policy if Codex used; Codex: execute only approved candidate in disposable checkout; Web: independently review and produce coordinated overlays; Developer: accept/publish. STF-01 only after A2-B review. No actual Codex execution claimed, no production/SD waiver, no live SQL or legacy services. Retain benchmark scope and failure evidence; unknown timings unknown.
