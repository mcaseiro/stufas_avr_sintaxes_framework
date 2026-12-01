---
protocol: CC-KEP
protocol_version: 0.1.0
document_id: STUFAS-AVR-MASTER_ROADMAP
category: roadmap
context_label: stufas
subject: MASTER_ROADMAP
revision: 5
status: draft
created_at: "2026-12-01T05:20:45.397679+00:00"
source: "STF-00-A2-B reviewed developer compiler evidence and canonical snapshots"
relations: [STUFAS-INTEGRATION-THREE-REPOSITORY-CONTRACT]
---

# STUFAS master roadmap — one project, three repository modules

Revision 5 (A2-B), 01/12/2026. STF-00-I, STF-00-A1-H01 and STF-00-A2-A accepted/published and snapshots verified. A2-B compiled evidence review and watermark design delivered, local acceptance pending. All subsequent implementation is planned. Shared roadmap and integration revision must be delivered as full-file overlays to all three repositories at every project milestone, including knowledge-only updates where code is unchanged. This is a coordinated set, not an atomic distributed Git commit. Do not advance until the set has been accepted, published and verified. Preserve historical knowledge and audit events; use new revisions and canonical hashes.

| Stage | AVR framework | Core Java/Drools | Web Laravel/Vite | Exit gate |
|---|---|---|---|---|
| STF-00-I | Initial import accepted | Initial import accepted | Initial import accepted | Three exact clean Git snapshots, 53 infrastructure tests each; public redistribution/secret audit not established |
| STF-00-A1 | New bounded decoder and volatile serial mock, native tests, AVR build/upload recipes | KB/roadmap only | KB/roadmap only | Accepted H01: native, corrected size, prompted upload, UART and hex console PASS; no production image |
| STF-00-A2-A | Accepted: two matching builds, H01 hash, 3582 B flash / 262 B static SRAM | Static historical dependency/rules inventory and security triage | Static historical schema/routes/dependency inventory and security triage | Two matching builds and H01 reference or reviewed explanation; three accepted snapshots, no legacy execution |
| STF-00-A2-B | Delivered: source-bound replay, compiled paths, near flash and ISR accounting; watermark design; historical build deferred | Review compatibility gaps and advisory evidence | Review schema mapping and advisory evidence | Replay evidence and accept explicit legacy-build/runtime watermark gaps; no qualified global bound or legacy network activity |
| STF-01-A/B | Formal 4BCP grammar, registry and golden/malformed fixtures; bench profile review | Consumer vectors and unsigned ID tests | Registry/seed reconciliation | Approve grammar and units, distinguish bench and real protocol |
| STF-02-A/B | Static registry, typed storage, nonblocking streaming, debug watermark implementation and physical measurements; extend no-heap verification | Contract consumer tests | Device capability read-model spec | Verified worst-case RAM/stack, fixed bindings, no request heap |
| STF-03-A/B | Transport framing for real Ethernet/serial, version/registry digest, auth/replay design | Java reference transport, retries, bounded queues | Authenticated API contract | Fragmentation/coalescing, deadlines and compatibility; no unauthenticated effect |
| STF-04-A/B/C | Real device drivers, safe deadlines, mandatory SD journal, offline recovery, watchdog, fault HIL | Reconcile observed/desired/confirmed, uncertain state, dedupe | Recovery and audit visibility | Safe boot, SD readback/power-cut tests, controller-offline tests, resource budget; no live crop deployment |
| STF-05-DB-A/B | Pin registry and fixture release | Own operational SQL scripts and event/rule/audit schema | Own shared and Web SQL scripts, single Python runner and pinned schema release manifest | Fresh isolated DB, immutable global order/checksum ledger, DBA account provisioning and exact table grants/negative tests, seed scenario, repeat install zero changes |
| STF-05-APP-A/B | Mock adapter / qualified interfaces | Modern supported Java/Drools, reviewed SBOM/dependencies/security, sampling completeness/quality, API gateway | Modern Laravel/Vite scaffold, reviewed SBOM/dependencies/security, RBAC, no active Laravel migrations, scenario demo | Lock versions, contract/integration tests, no raw Web-to-AVR |
| STF-06-A/B/C | Qualified capabilities | Crop knowledge, simulation, explainable decisions | Owner-approved enterprise Windows-10-inspired flat Metro IHM, inventory, monitoring, rules, commands, alerts, audit and reports | Rule provenance, access control, browser/mobile/accessibility and fixture acceptance |
| STF-07-A/B | Electrical, environmental, long-running and power-loss field qualification | Integrated fault recovery and runbook | Production backup/security/runbook | Explicit field authorization; qualified hardware/SD/network, no uncontrolled output |

## Current order and mandatory NEXT
Developer: apply exact A2-B overlays on accepted A2-A bases, verify tests/KB/shared hashes and run make avr-evidence-review EVIDENCE=/absolute/path/A2-o53ou7qh.zip at AVR root. Accept scoped historical-build and watermark gaps, review license/secret publication gate. Conditional on GREEN exact stage, commit/push all three, verify clean HEAD=origin/main/fsck and upload three full Git snapshots. Web verifies and prepares STF-01-A formal registry/grammar/golden vectors; Codex only authorized disposable candidate; Web review/coordinated overlays; developer acceptance/publication. No upload or DB/legacy execution in A2-B.
