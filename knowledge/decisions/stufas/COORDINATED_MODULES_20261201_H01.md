---
protocol: CC-KEP
protocol_version: 0.1.0
document_id: STUFAS-AVR-COORDINATED_MODULES
category: decisions
context_label: stufas
subject: COORDINATED_MODULES
revision: 2
status: draft
created_at: "2026-12-01T04:31:48.905926+00:00"
source: "2026-12-01 STF-00-A1-H01 owner logs and reviewed host correction"
relations: [STUFAS-INTEGRATION-THREE-REPOSITORY-CONTRACT]
---


## H01 owner-approved DBA provisioning requirement (STF-05-DB)

Provide an explicit DBA runbook for separate `stufas_schema`, `stufas_web`, `stufas_core` accounts; names are proposed, not created. Use exact account host restrictions for chosen deployment (local loopback if co-located, otherwise approved specific server identity and TLS), independently generated passwords outside Git, no root credentials in applications. The schema account gets only required schema-scoped DDL/DML/ledger permissions, never global privileges or GRANT OPTION; DBA alone creates users and grants. Disable or otherwise restrict schema credentials outside controlled upgrades. Web reads shared inventory and authorized Core read projections; writes only Web-owned admin/identity and designated shared inventory tables; no Core state/result/rule-execution or operational audit mutation. Core reads shared capability registry and required authorized operator intention projections, writes only its operational tables; no Web identity/RBAC writes. Append-only audit tables get INSERT and necessary SELECT, no UPDATE/DELETE from either runtime. No runtime CREATE/ALTER/DROP/TRUNCATE, no cross-domain bypass via broad database wildcard grants, no AVR SQL account. No direct Web-to-AVR commands. Specific table names and column/procedure rights must come from reviewed schema, not invented now. Include executable reviewed CREATE USER/GRANT/REVOKE/SHOW GRANTS commands for chosen MySQL/MariaDB versions, separate credential configuration in Laravel and Java, positive operations and negative permission probes with each runtime identity, audit append-only proof, no secrets in logs, rotation and revocation procedure. No live SQL or provisional wildcard grant now. Preserve one runner and one ordered release ledger.


## H01 corrected host usage (supersedes earlier explicit example)

After normalizing future-dated files, run `make avr-native`, `make avr-mock`, `make avr-release-core`. Section output is `avr-size -A`; budget still enforced by avr_memory_gate.py. Run `make avr-ports` to list candidates without opening them. `make avr-upload-mock APPROVE=YES` prompts for a USB device even if only one is detected. `make avr-serial-bench APPROVE=YES PYTHON="$PWD/runtime/serial-venv/bin/python"` and `make avr-serial-console APPROVE=YES PYTHON="$PWD/runtime/serial-venv/bin/python"` prompt independently. Use explicit `PORT=/dev/serial/by-id/usb-1a86_USB_Serial-if00-port0` if verified on this machine, or the selected ttyUSB/ttyACM device; alias not unique hardware identity. If non-interactive, explicit PORT is required. Replug only when serial operations are stopped; verify selected isolated board, check dialout permissions. No actual port opened by discovery. No production upload. Display-only `id`, `module_id`, `device_id`, `sensor_id`, `actuator_id`, `command_id`, `argument_id`, `4bcp_id`, `_4BCP_UUID` fields in the reserved FFFF namespace are formatted `0xFFFF....` in human output; wire JSON numbers and internal comparisons unchanged. Module identity is not returned by mock v0. Interactive TX prints raw hexadecimal payload bytes.

Owner approved enterprise Metro IHM; no implementation yet.
