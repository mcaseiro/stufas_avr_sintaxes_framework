---
protocol: CC-KEP
protocol_version: 0.1.0
document_id: STUFAS-AVR-MASTER_ROADMAP
category: roadmap
context_label: stufas
subject: MASTER_ROADMAP
revision: 2
status: draft
created_at: "2026-12-01T03:56:40.674403+00:00"
source: "2026-12-01 owner instructions and verified Git snapshots; STF-00-A1 review"
relations: [STUFAS-INTEGRATION-THREE-REPOSITORY-CONTRACT]
---

# STUFAS master roadmap — one project, three repository modules

Revision 2, 01/12/2026. STF-00-I is published per developer logs and independently verified uploaded snapshots; no new code in those commits. STF-00-A1 is the AVR-first bench slice delivered for local acceptance. All subsequent work is planned. Shared roadmap and integration revision must be delivered as full-file overlays to all three repositories at every project milestone, including knowledge-only updates where code is unchanged. This is a coordinated set, not an atomic distributed Git commit. Do not advance until the set has been accepted, published and verified. Preserve historical knowledge and audit events; use new revisions and canonical hashes.

| Stage | AVR framework | Core Java/Drools | Web Laravel/Vite | Exit gate |
|---|---|---|---|---|
| STF-00-I | Initial import accepted | Initial import accepted | Initial import accepted | Three exact clean Git snapshots, 53 infrastructure tests each; public redistribution/secret audit not established |
| STF-00-A1 | New bounded decoder and volatile serial mock, native tests, AVR build/upload recipes | KB/roadmap only | KB/roadmap only | Native PASS; AVR compile, static section report, bare Mega UART acceptance pending; no production image |
| STF-00-A2 | Historical build baseline if recoverable, compiler pin, map/stack evidence, compare old and new | Historical dependency/rules inventory | Historical schema/routes inventory | Record reproducibility gaps; no legacy network activity |
| STF-01-A/B | Formal 4BCP grammar, registry and golden/malformed fixtures; bench profile review | Consumer vectors and unsigned ID tests | Registry/seed reconciliation | Approve grammar and units, distinguish bench and real protocol |
| STF-02-A/B | Static registry, typed storage, streaming, resource/stack measurements; extend no-heap verification | Contract consumer tests | Device capability read-model spec | Verified worst-case RAM/stack, fixed bindings, no request heap |
| STF-03-A/B | Transport framing for real Ethernet/serial, version/registry digest, auth/replay design | Java reference transport, retries, bounded queues | Authenticated API contract | Fragmentation/coalescing, deadlines and compatibility; no unauthenticated effect |
| STF-04-A/B/C | Real device drivers, safe deadlines, mandatory SD journal, offline recovery, watchdog, fault HIL | Reconcile observed/desired/confirmed, uncertain state, dedupe | Recovery and audit visibility | Safe boot, SD readback/power-cut tests, controller-offline tests, resource budget; no live crop deployment |
| STF-05-DB-A/B | Pin registry and fixture release | Own operational SQL scripts and event/rule/audit schema | Own shared and Web SQL scripts, single Python runner and pinned schema release manifest | Fresh isolated DB, immutable global order/checksum ledger, least privilege, seed scenario, repeat install zero changes |
| STF-05-APP-A/B | Mock adapter / qualified interfaces | Modern supported Java/Drools, sampling completeness/quality, API gateway | Modern Laravel/Vite scaffold, RBAC, no active Laravel migrations, scenario demo | Lock versions, contract/integration tests, no raw Web-to-AVR |
| STF-06-A/B/C | Qualified capabilities | Crop knowledge, simulation, explainable decisions | Enterprise Windows-10-inspired flat Metro IHM, inventory, monitoring, rules, commands, alerts, audit and reports | Rule provenance, access control, browser/mobile/accessibility and fixture acceptance |
| STF-07-A/B | Electrical, environmental, long-running and power-loss field qualification | Integrated fault recovery and runbook | Production backup/security/runbook | Explicit field authorization; qualified hardware/SD/network, no uncontrolled output |

## Current order and mandatory NEXT
Developer: apply all STF-00-A1 overlays to exact bases, test and validate KB; on AVR install/identify toolchain, compile native and AVR mock + release library, inspect map/sections, upload only to isolated bare 16 MHz Mega2560 with explicit port/approval, run Python serial bench. If any failure, stop and send logs. After green, manifest-stage, commit/push each, verify main=origin/main clean/fsck, upload all three full Git ZIPs. Web: independently verify the new compatibility set and review STF-00-A2/STF-01 scope; Codex: execute only a reviewed committed bounded task in disposable checkout; Web: review candidate and deliver synchronized canonical overlays; Developer: acceptance/publication. No pretend Codex run; current direct Web-authored bench slice requested by owner, candidate CLI not available. Bench slice does not replace unimplemented production safety or legacy baseline gates.

Every phase retains measured timing when available, unknown otherwise; do not fabricate Web/Codex/board durations. New shared database ownership decision below and integration rev2; no schema implemented. No fourth repository unless later justified and approved. No deployments or live actuation without separate approval and safety gates.
