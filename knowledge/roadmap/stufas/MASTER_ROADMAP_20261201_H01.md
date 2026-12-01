---
protocol: CC-KEP
protocol_version: 0.1.0
document_id: STUFAS-AVR-MASTER_ROADMAP
category: roadmap
context_label: stufas
subject: MASTER_ROADMAP
revision: 3
status: draft
created_at: "2026-12-01T04:31:48.905926+00:00"
source: "2026-12-01 STF-00-A1-H01 owner logs and reviewed host correction"
relations: [STUFAS-INTEGRATION-THREE-REPOSITORY-CONTRACT]
---

# STUFAS master roadmap — one project, three repository modules

Revision 3 (H01), 01/12/2026. STF-00-I is published per developer logs and independently verified uploaded snapshots; no new code in those commits. STF-00-A1 has developer-reported physical UART PASS; H01 cumulative host correction awaits full corrected acceptance. All subsequent work is planned. Shared roadmap and integration revision must be delivered as full-file overlays to all three repositories at every project milestone, including knowledge-only updates where code is unchanged. This is a coordinated set, not an atomic distributed Git commit. Do not advance until the set has been accepted, published and verified. Preserve historical knowledge and audit events; use new revisions and canonical hashes.

| Stage | AVR framework | Core Java/Drools | Web Laravel/Vite | Exit gate |
|---|---|---|---|---|
| STF-00-I | Initial import accepted | Initial import accepted | Initial import accepted | Three exact clean Git snapshots, 53 infrastructure tests each; public redistribution/secret audit not established |
| STF-00-A1 | New bounded decoder and volatile serial mock, native tests, AVR build/upload recipes | KB/roadmap only | KB/roadmap only | Native, AVR compile/link, direct flash and physical UART PASS per developer; H01 portable size/port/hex correction, static budget and reacceptance pending; no production image |
| STF-00-A2 | Historical build baseline if recoverable, compiler pin, map/stack evidence, compare old and new | Historical dependency/rules inventory | Historical schema/routes inventory | Record reproducibility gaps; no legacy network activity |
| STF-01-A/B | Formal 4BCP grammar, registry and golden/malformed fixtures; bench profile review | Consumer vectors and unsigned ID tests | Registry/seed reconciliation | Approve grammar and units, distinguish bench and real protocol |
| STF-02-A/B | Static registry, typed storage, streaming, resource/stack measurements; extend no-heap verification | Contract consumer tests | Device capability read-model spec | Verified worst-case RAM/stack, fixed bindings, no request heap |
| STF-03-A/B | Transport framing for real Ethernet/serial, version/registry digest, auth/replay design | Java reference transport, retries, bounded queues | Authenticated API contract | Fragmentation/coalescing, deadlines and compatibility; no unauthenticated effect |
| STF-04-A/B/C | Real device drivers, safe deadlines, mandatory SD journal, offline recovery, watchdog, fault HIL | Reconcile observed/desired/confirmed, uncertain state, dedupe | Recovery and audit visibility | Safe boot, SD readback/power-cut tests, controller-offline tests, resource budget; no live crop deployment |
| STF-05-DB-A/B | Pin registry and fixture release | Own operational SQL scripts and event/rule/audit schema | Own shared and Web SQL scripts, single Python runner and pinned schema release manifest | Fresh isolated DB, immutable global order/checksum ledger, DBA account provisioning and exact table grants/negative tests, seed scenario, repeat install zero changes |
| STF-05-APP-A/B | Mock adapter / qualified interfaces | Modern supported Java/Drools, sampling completeness/quality, API gateway | Modern Laravel/Vite scaffold, RBAC, no active Laravel migrations, scenario demo | Lock versions, contract/integration tests, no raw Web-to-AVR |
| STF-06-A/B/C | Qualified capabilities | Crop knowledge, simulation, explainable decisions | Owner-approved enterprise Windows-10-inspired flat Metro IHM, inventory, monitoring, rules, commands, alerts, audit and reports | Rule provenance, access control, browser/mobile/accessibility and fixture acceptance |
| STF-07-A/B | Electrical, environmental, long-running and power-loss field qualification | Integrated fault recovery and runbook | Production backup/security/runbook | Explicit field authorization; qualified hardware/SD/network, no uncontrolled output |

## Current order and mandatory NEXT
Developer: apply cumulative STF-00-A1-H01 set to exact original bases with A1 changes unstaged; normalize future timestamps, verify all manifests and KB, run native/AVR mock/release, static memory gate, isolated prompted upload and Python serial bench/console (hex identifiers). Stop on failure and retain logs. Only after all green, exact stage, commit/push all three, verify clean synchronized Git and upload three full snapshots plus hardware evidence. Web verifies set and prepares STF-00-A2 reviewed task; Codex executes only bounded approved candidate in disposable checkout; Web reviews and delivers coordinated overlays; Developer accepts/publishes. No actual Codex run claimed. Record measured timing for successful and failed attempts; unknown duration explicitly unknown. No production safety/SD waiver, no SQL execution, no new repository.
