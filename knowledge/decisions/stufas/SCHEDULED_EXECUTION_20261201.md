---
protocol: CC-KEP
protocol_version: 0.1.0
document_id: STUFAS-AVR-SCHEDULED_EXECUTION
category: decisions
context_label: stufas
subject: SCHEDULED_EXECUTION
revision: 1
status: draft
created_at: "2026-12-01T07:41:12.830544+00:00"
source: "STF-02-B1 verified STF-02-A snapshots and scheduler candidate"
relations: [STUFAS-INTEGRATION-THREE-REPOSITORY-CONTRACT]
---



## STF-02-B1 scheduler and evidence
`protocol/4bcp/scheduled-capabilities.json` SHA256 `3bf5e594731a92addc757b78cdddce4b35505e3efa6feb741f8ce87e2ebc2183` is the identical AVR-owned consumer contract. ProtectedAppliance remains the sole logical state owner; scheduler holds fixed 220-byte ingress, frozen per-actuator on/duration values, 11-byte digit buffer and cursor, no full JSON buffer. Fixed response text in near flash on AVR; one byte RX and at most one TX byte per foreground iteration; token transitions may yield no byte. No blocking wait on UDRE; expiry runs regardless of TX readiness. Synthetic sensor fields and mock-serial-v0 bytes unchanged for isolated requests. The response is a dispatch-time snapshot, not current observation; local expiry may occur before it is delivered. Software busy ends when LF is handed to UART, not proof of physical line completion. Compliant host waits for full LF before sending; no pipelining. Bytes/UART abort during busy are dropped, no mutation/no additional ack; quarantine until 500ms without RX, each dropped byte extends idle requirement. Timeout colliding byte is dropped while timeout error pending (intentional difference from legacy synchronous framing). Transport recovery is bench-only, not authenticated. No physical appliance I/O (UART/timer bench only), durability or module identity. No hardware or worst-case timing proof. The linked candidate has a separate makefile and evidence collector, provisional static budget 2048 B SRAM / 65536 B flash; source-bound fresh evidence mandatory. B2 separately reviews target and safely instruments watermark, then explicit isolated hardware acceptance. No release profile or physical actuation.

Log-first doctrine: `doctrine/project/extensions/20261201_LOG_EVIDENCE.md` applies to all three modules, with timestamped full logs outside Git, immediate exit status, measured phase timing, distinct attempts and concise chat/attachments. No change to upstream pinned doctrine, no implicit publication.

# Log-first evidence and coordinated delivery — global working doctrine

- LOG_FIRST_EVIDENCE: For substantial build, test, acceptance, staging, publication verification and snapshot phases, preserve complete stdout/stderr in a uniquely named timestamped log outside repositories, record the actual exit status immediately from the same invocation and retain failures/retries separately. Use concise chat summaries with full reviewed log attachments rather than pasting verbose consoles. A success marker is allowed only after every required gate completes; summaries and grep are not substitutes for reading the full log. Include measured per-phase elapsed time and SHA-256 evidence digests, review/redact secrets in copies before sharing, retain private originals securely and disclose redactions. Never infer success from a later shell status.
- GUARDED_DELIVERY_WORKFLOW: Prefer a reviewed stage-specific helper or concise guarded command group for multi-repository milestones, with explicit apply, accept, stage, verify-published and snapshot modes; separate human publication and any hardware/DB actions behind explicit approval. Use strict shell error handling, exact base and clean-tree checks, integrity and manifest verification, shared contract digests, exact staging, fetch and post-publication checks; attach complete clean .git plus tracked snapshots for all coordinated modules. Include concise commands and the full continuation procedure in a cumulative Markdown resume. No automatic commits, pushes, uploads to hardware or database execution; no bypass of existing safety and benchmark rules.

Developer approved 01/12/2026. This is a reviewed project extension adopting globally applicable policy; existing pinned doctrine is preserved. Propagate separately to standalone chatgpt-codex and other projects through their own reviewed source/overlay lifecycle; no claim those repositories have already changed. Keep technical English, pt_BR operator content, dd/mm/yyyy. Attach logs, not terminal walls. The authoritative accepted state is the committed snapshot plus independently reviewed evidence, not a success keyword. Log timestamps are labels, not proof of elapsed time; use monotonic measurement and retain unknowns. Interactive gates require a real terminal; do not redirect away required prompts. Never record credentials or indiscriminately share private logs. Stage-specific helper must be reviewable and syntax tested; distinguish end-to-end tests from dry runs. Partial multi-repo operations are not atomic: stop, diagnose and reconcile actual state, never reset indiscriminately.

Developer: apply the three STF-02-B1 overlays to verified STF-02-A commits; run all offline gates, linked AVR candidate evidence collector, review actual resource evidence and no board upload; if green and publication reviewed, stage exact paths, commit/push/fetch and upload three complete Git ZIPs, full timestamped acceptance/publication logs and fresh B1 evidence ZIP. Web: verify the set and inspect the new ELF/map/disassembly/.su before preparing STF-02-B2 diagnostic-only stack watermark and isolated board tests; Codex only under approved disposable policy; Web review; Developer explicit board approval and acceptance. No real GPIO, network, SQL, SD or production authority.
