---
supersedes: STUFAS_INTEGRATION, STUFAS_DATABASE
---
# STF-00-A1 owner clarification and reviewed decisions

- STUFAS_INTEGRATION: One project stufas, three independently versioned repository modules. AVR owns protocol and physical safety; Core owns policy/gateway and operational persistence; Web owns administration/shared schema authority and IHM. All milestones deliver synchronized roadmap/integration/knowledge overlays to all three; release gate requires three accepted snapshots. API remains control boundary, no direct Web-to-AVR commands.
- STUFAS_DATABASE: One logical SQL authority and immutable global migration sequence. Web owns shared/web SQL plus sole Python runner and release lock; Core owns operational SQL. Exact pinned Core checkout and hashes, no duplicated SQL or active Laravel migrations; historical legacy migrations immutable evidence. No SQL implementation or execution until reviewed DB stage.
- STUFAS_BARE_BOARD: STF-00-A1 mock serial-only firmware uses compile-time debug and mock flags, no physical peripherals or GPIO actuation, no production upload. Non-debug core is separate from mock code. Mandatory local AVR compiler/size and isolated board serial acceptance; production safety/SD never waived.
- STUFAS_IHM: Modern Laravel/Vite UI after AVR stages, Windows 10-inspired Metro flat square widgets, no shadows/decorative borders, accessible focus and contrast, technical English and pt_BR operator text.
