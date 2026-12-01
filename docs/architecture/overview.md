# STUFAS — three-repository architecture and authority

**Status:** accepted design direction and planned contracts; no new application implementation. Historical source review is not hardware qualification. Repository labels are suggested local names, not remote URLs.

| Repository | Owns | Does not own |
|---|---|---|
| AVR | Device registry and physical binding, validated 4BCP execution, local interlocks, SD state journal and crash recovery; versioned canonical 4BCP grammar/registry and golden vectors | Crop rules, web users or centralized DB |
| Core | Java network/serial adapters, discovery/sampling normalization, coherence windows, Drools crop KB, policy-to-action gateway, command correlation and recovery reconciliation | Raw GPIO, arbitrary remote memory writes, direct web database manipulation |
| Web | Modern Laravel + Vite operator UI, identity/RBAC, authorized intentions, installation inventory, historical data, audit, reporting and read-only mirrored protocol registry | GPIO, binary device mutation, bypass of core or local AVR safety |

Intended flow: sensor -> AVR typed sample -> 4BCP transport -> Core normalization -> Drools facts -> action intention -> policy gateway -> AVR validation and durable state transition -> observed/acknowledged state -> Core reconciliation -> Web persistence and operator visibility. Web operator intentions follow the same gateway. Historic flow: Java polls web REST mock endpoint; no active end-to-end binary integration in the provided snapshots. Historical AVR receives binary MessagePack and responds in HTTP-like JSON. Preserve legacy compatibility evidence separately from planned contracts.

Deployment: ATmega2560 (8 KiB SRAM, 256 KiB flash, 4 KiB EEPROM); original comments target 2 KiB SRAM (unproven), lower 64 KiB near program-memory placement. ENC28J60 separate packet RAM; local SPI/I2C/DHT/GPIO; Ethernet backhaul. Author proposes modules at ~40 m, ~20 m nominal sensor reach; not a universal SPI limit. Qualify cable/EMC/grounding, power, environment, relay drivers and safe state per installation. Central computer and web may be co-located or distinct; topology undecided. No live hardware contact/deploy without separate explicit approval.

Authority: local firmware safety and physical truth > authenticated authorized control intent > agricultural policy recommendation > operator display. Do not assert physical success based on a request, GPIO output alone, or DB update. Record commanded, observed, confirmed and uncertain states separately. No physical rollback promise. Sensor and actuator identities are logical, not memory addresses. Unknown firmware/registry version is incompatible until explicitly negotiated. No new APIs, schema or wire format have been implemented.
