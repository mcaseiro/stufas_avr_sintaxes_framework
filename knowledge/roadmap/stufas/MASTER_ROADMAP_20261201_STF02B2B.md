---
protocol: CC-KEP
protocol_version: 0.1.0
document_id: STUFAS-AVR-MASTER_ROADMAP
category: roadmap
context_label: stufas
subject: MASTER_ROADMAP
revision: 11
status: draft
created_at: "2026-12-01T08:31:00+00:00"
source: "STF-02-B2B verified B2A source and compiler archives"
relations: [STUFAS-INTEGRATION-THREE-REPOSITORY-CONTRACT]
---

# STUFAS master roadmap — one project, three repository modules

Revision 11 (STF-02-B2B), 01/12/2026. STF-00-I, STF-00-A1-H01 and STF-00-A2-A accepted/published and snapshots verified. A2-B accepted/published and snapshots verified. STF-01-A accepted/published and snapshots verified. STF-01-B accepted/published and snapshots verified. STF-02-A accepted/published and snapshots verified. STF-02-B1 accepted/published and snapshots/evidence verified. STF-02-B2A accepted/published and two identical linked images independently reviewed; B2B bench harness delivered pending physical acceptance. Subsequent implementation is planned. Shared roadmap and integration revision must be delivered as full-file overlays to all three repositories at every project milestone, including knowledge-only updates where code is unchanged. This is a coordinated set, not an atomic distributed Git commit. Do not advance until the set has been accepted, published and verified. Preserve historical knowledge and audit events; use new revisions and canonical hashes.

| Stage | AVR framework | Core Java/Drools | Web Laravel/Vite | Exit gate |
|---|---|---|---|---|
| STF-00-I | Initial import accepted | Initial import accepted | Initial import accepted | Three exact clean Git snapshots, 53 infrastructure tests each; public redistribution/secret audit not established |
| STF-00-A1 | New bounded decoder and volatile serial mock, native tests, AVR build/upload recipes | KB/roadmap only | KB/roadmap only | Accepted H01: native, corrected size, prompted upload, UART and hex console PASS; no production image |
| STF-00-A2-A | Accepted: two matching builds, H01 hash, 3582 B flash / 262 B static SRAM | Static historical dependency/rules inventory and security triage | Static historical schema/routes/dependency inventory and security triage | Two matching builds and H01 reference or reviewed explanation; three accepted snapshots, no legacy execution |
| STF-00-A2-B | Accepted: source-bound replay, compiled paths, near flash and ISR accounting; watermark design; historical build deferred | Review compatibility gaps and advisory evidence | Review schema mapping and advisory evidence | Replay evidence and accept explicit legacy-build/runtime watermark gaps; no qualified global bound or legacy network activity |
| STF-01-A | Accepted: 28 historical IDs, 33 exact decoder vectors, formal mock grammar | Pinned copy; standalone Java unsigned and 9 positive encoding witnesses | Pinned copy; 64-bit PHP projection, 23/5 seed reconciliation | Verify exact contract hashes, offline witnesses, grammar and scoped bench units; no firmware changes |
| STF-01-B | Accepted: actual C++ frame/response oracle, 33 golden and 12648 differential cases | Independent Java bounded decoder/framer, exact result parity | Strict raw mock response/read-model validator; 100 response fixtures | 43 framing scenarios / 58 events, 66 accepted / 34 rejected responses; production transport remains STF-03 |
| STF-02-A | Accepted: isolated fixed-binding candidate, scoped no-heap witness, separate target object build | Pinned capability consumer contract | Pinned capability read model | Native candidate and prior compatibility, local AVR relocatable object reports, no upload |
| STF-02-B1 | Accepted: integrated bounded nonblocking scheduler, frozen response snapshot, separate target build | Pinned candidate capability | Pinned read-model semantics | Native oracle, fresh linked candidate resource evidence, no board upload |
| STF-02-B2A | Accepted: B1 compiled review, separate diagnostic image and safe watermark candidate | Pinned diagnostic contract | Pinned diagnostic contract | Host witness and actual diagnostic link/evidence; independent assembly review before upload |
| STF-02-B2B | Delivered: guarded isolated diagnostic and normal B1 board qualification | Contract consumer checks | Capability and recovery visibility | Explicit bare-board approval, observed watermark, actual serial tests and timing evidence; no real GPIO |
| STF-03-A/B | Transport framing for real Ethernet/serial, version/registry digest, auth/replay design | Java reference transport, retries, bounded queues | Authenticated API contract | Fragmentation/coalescing, deadlines and compatibility; no unauthenticated effect |
| STF-04-A/B/C | Real device drivers, safe deadlines, mandatory SD journal, offline recovery, watchdog, fault HIL | Reconcile observed/desired/confirmed, uncertain state, dedupe | Recovery and audit visibility | Safe boot, SD readback/power-cut tests, controller-offline tests, resource budget; no live crop deployment |
| STF-05-DB-A/B | Pin registry and fixture release | Own operational SQL scripts and event/rule/audit schema | Own shared and Web SQL scripts, single Python runner and pinned schema release manifest | Fresh isolated DB, immutable global order/checksum ledger, DBA account provisioning and exact table grants/negative tests, seed scenario, repeat install zero changes |
| STF-05-APP-A/B | Mock adapter / qualified interfaces | Modern supported Java/Drools, reviewed SBOM/dependencies/security, sampling completeness/quality, API gateway | Modern Laravel/Vite scaffold, reviewed SBOM/dependencies/security, RBAC, no active Laravel migrations, scenario demo | Lock versions, contract/integration tests, no raw Web-to-AVR |
| STF-06-A/B/C | Qualified capabilities | Crop knowledge, simulation, explainable decisions | Owner-approved enterprise Windows-10-inspired flat Metro IHM, inventory, monitoring, rules, commands, alerts, audit and reports | Rule provenance, access control, browser/mobile/accessibility and fixture acceptance |
| STF-07-A/B | Electrical, environmental, long-running and power-loss field qualification | Integrated fault recovery and runbook | Production backup/security/runbook | Explicit field authorization; qualified hardware/SD/network, no uncontrolled output |

## Current order and mandatory NEXT
Developer: apply all three STF-02-B2B overlays and run offline gates (no board access); then explicitly authorize the separate isolated USB-only bench, capture three diagnostic reset reports and 32 normal serial responses with exact pinned images, preserve complete logs and receipt. Stop on any failure; no automatic recovery or staging. Attach reviewed full logs, receipt and raw report/response evidence. Web: independently review physical evidence; only after GREEN issue exact staging/publication instructions, verify three clean published snapshots and record final qualification. STF-03-A remains blocked until that closure. Codex only with authorized disposable policy; no production control, GPIO, SQL, SD, or live network.
