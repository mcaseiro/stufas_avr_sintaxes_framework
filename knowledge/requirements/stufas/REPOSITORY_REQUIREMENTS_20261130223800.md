---
protocol: CC-KEP
protocol_version: 0.1.0
document_id: STUFAS-AVR-REPOSITORY_REQUIREMENTS
category: requirements
context_label: stufas
subject: REPOSITORY_REQUIREMENTS
revision: 1
status: draft
created_at: "2026-11-30T23:36:19-03:00"
source: "author observations and archived source review; initial import precommit"
relations: [STUFAS-INTEGRATION-THREE-REPOSITORY-CONTRACT]
---

# AVR framework developer guide — historical usage and future API

Start with root `make kb-hydrate`, `make kb-verify`, `make bootstrap`, `make session-readiness`, `make audit-verify`, `make test`. Read doctrine and active roadmap. The historical PlatformIO project is under `legacy/`; original `platformio.ini`, `extra_script.py`, `src/main.cpp`, `lib/sintaxes-lib/` and bundled `.pio/libdeps` are preserved. Do not execute `legacy/upload.sh` or connect hardware at initial import. After STF-00-A reviewed toolchain and dependency pinning, build in disposable isolated copy of `legacy/` using the actual PlatformIO environment (`mega`), offline when possible; record exact version and build invocation, `.elf`, `.map`, `avr-size`, `avr-nm --print-size --size-sort`, `avr-objdump -h`. No verified build command/flash recipe supplied yet. Legacy source may not build with current tooling. UART config mismatch 112500 vs 115200, hardcoded IP/MAC, prototype LEDs, no commissioned valve evidence.

Use the archived master review for class-by-class evidence and memory estimates. Entry point static DHT21 pins 40/41, BME280 I2C 0x76/77, DN20 mapped to LEDs 22–24, ENC28J60 UIPEthernet. API locations: `ApplianceMemmoryHandler` registry, `LocalBuffers`, `_4BCPContainer`, `MsgPackHandler`, `CommandsHandler`, `Responses`, `MachineState`, sensor/actuator base and hardware classes; `defines` protocol vocabulary and PROGMEM response templates. Original `newLoop()` resets scratch and handlers; no guarantee of all state reset. 452 B scratch, 880 B GET_DATA temp arrays, ~2288 B declared container estimate; not measured. Follow SD and protected-memory document. Actual hardware interfaces differ from SPI; no guaranteed 20 m SPI. Original diagnostics and flash-resident vocabulary preserved, and LTO/near-PROGMEM constraints documented. Add appliance profile and pin/clock/SD/Ethernet contention analysis before HIL.

Future user documentation under docs: installation/toolchain, appliance profile declaration and immutable capability registry, how to implement sensor/actuator driver with bounded memory, lifecycle & interrupts, 4BCP packet examples/limits/errors, serial/Ethernet framing, state journal/recovery, wiring and safe bench qualification, memory/flash/stack budget, compatibility and release notes. Each milestone must document actual API with compilable examples once implemented; current guide explicitly historical and not a working production recipe.


All application implementations prohibited at STF-00-I; docs, original archive and local Codex infrastructure only.
