# Integration documentation

Canonical indexed initial cross-repository contract: [integration contract](../../knowledge/contexts/stufas/integration/THREE_REPOSITORY_CONTRACT_20261130223800.md). Shared architectural overview: [overview](../architecture/overview.md). Same contract bytes in AVR, Core and Web. Copying it under the supported `contexts` category makes it searchable/exportable with the pinned Codex tool (top-level `knowledge/integration` would not be indexed). Future reviewed revisions supersede, do not rewrite immutable historical revisions.

## Revision 2 — 01/12/2026

Read [current integrated KB](../../knowledge/contexts/stufas/integration/THREE_REPOSITORY_CONTRACT_20261201.md), [compatibility record](compatibility-20261201.md), [database authority](database-authority.md), [IHM design](web-ihm-design.md), [bench protocol](serial-bench-v0.md) and [master roadmap](../roadmap.md). Rev1 is historical, rev2 is the current coordinated design. Exact same integration and roadmap in all three modules; no live end-to-end integration.

## Revision 3 — H01
Read [current integration contract](../../knowledge/contexts/stufas/integration/THREE_REPOSITORY_CONTRACT_20261201_H01.md), [H01 witness](../validation/stf-00-a1-h01.md) and updated roadmap/database/serial docs. Rev2 historical; H01 cumulative correction pending acceptance.

## Revision 4 — A2-A
Read [current integration](../../knowledge/contexts/stufas/integration/THREE_REPOSITORY_CONTRACT_20261201_A2.md), [acceptance](../validation/stf-00-a2-a.md), [local inventory](../validation/stf-00-a2-historical-inventory.md), [roadmap](../roadmap.md). H01 is accepted; A2-A is pending local evidence.

## Revision 5 — A2-B
Read [current integration](../../knowledge/contexts/stufas/integration/THREE_REPOSITORY_CONTRACT_20261201_A2B.md), [review](../validation/stf-00-a2-b.md) and [roadmap](../roadmap.md). A2-A accepted; A2-B pending acceptance.

## Revision 6 — STF-01-A
Read [current integration](../../knowledge/contexts/stufas/integration/THREE_REPOSITORY_CONTRACT_20261201_STF01A.md), [4BCP contract](../../protocol/4bcp/README.md), [validation](../validation/stf-01-a.md) and [roadmap](../roadmap.md). A2-B accepted; STF-01-A pending acceptance.

## Revision 7 — STF-01-B
Read [current integration](../../knowledge/contexts/stufas/integration/THREE_REPOSITORY_CONTRACT_20261201_STF01B.md), [validation](../validation/stf-01-b.md), [compatibility fixtures](../../protocol/4bcp/compatibility.json) and [roadmap](../roadmap.md). STF-01-A accepted; STF-01-B pending acceptance.

## STF-02-A
Read `docs/validation/stf-02-a.md` and integration revision 8; older continuation gates are historical. Use `make protected-check`; AVR additionally `make avr-protected-core` (objects only).

## STF-02-B1
Read `docs/validation/stf-02-b1.md` and integration revision 9. Use `make scheduled-check`; AVR additionally `make avr-scheduled-evidence` (fresh target build, no upload). Log-first doctrine applies. Older NEXT sections historical.

## STF-02-B2A
Read `docs/validation/stf-02-b2a.md` and integration revision 10. Run `make watermark-check`; AVR replay exact B1 evidence and compile fresh diagnostic image, no upload. Log-first doctrine applies.

## STF-02-B2B
Shared qualification-plan.json SHA256 `c5095eef21d4f2f56d82fe95d6e9830c096011682c77afcab5150b79d5fcd9eb`. Diagnostic and normal image inputs pinned. No physical qualification result yet; no app or firmware source change.

## STF-03-A
B2B physical and publication gates closed. Read revision 14 and docs/validation/stf-03-a.md. Run `make transport-check`; no firmware/network/DB changes. Use reviewed helper through generate-evidence (two logical ZIPs, multipart <40MB).
