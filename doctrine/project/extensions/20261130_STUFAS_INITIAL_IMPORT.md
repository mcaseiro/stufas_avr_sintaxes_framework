# STUFAS project-specific extension

- STUFAS_SOURCE_PRESERVATION: All admitted legacy files are byte-preserved and read-only evidence. Do not modernize, deploy, contact old endpoints or upload firmware during STF-00-I. New implementation requires reviewed milestone and approved policy.
- STUFAS_MEMORY_BOUNDARY: No untrusted serial/Ethernet input can directly mutate sensor objects, addresses or machine state; fixed-capacity typed validation and authorized dispatch are mandatory. AVR lacks general memory isolation; prove bounds, no first-party request-time heap and actual resource headroom.
- STUFAS_DURABLE_STATE: Every module requires internal SD nonvolatile last-valid-flow state, validated journal, safe offline crash recovery and reconciliation; no blind replay or acknowledgement before durable verified state.
- STUFAS_INTEGRATION: AVR owns canonical protocol specification/physical safety, Core owns policy/gateway, Web owns administration/persistence. Read shared integration KB and protect stable identities.
- STUFAS_PUBLICATION: No secrets or unreviewed private data; public push only after license/secret review. Preserve third-party notices, no blanket relicensing.
- STUFAS_DOCUMENTATION: Technical English, pt_BR operator content unless changed; document APIs/build/test/recovery in docs per stage, maintain local KB and integration revisions.
- STUFAS_DATABASE: Historical Laravel migrations are evidence only. Future Web DB authority to be approved as immutable database/post_up_scripts via Python runner, no competing migrations.

No override of upstream immutable safety, benchmark or NEXT rules. Repository responsibility: embedded runtime and 4BCP protocol authority. Active STF-00-I; publication by developer only. Read docs/architecture/protected-memory-and-sd-recovery.md and docs/roadmap.md. No actual application implementation approved by this import.
