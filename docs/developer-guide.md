# AVR framework developer guide — historical usage and future API

Start with root `make kb-hydrate`, `make kb-verify`, `make bootstrap`, `make session-readiness`, `make audit-verify`, `make test`. Read doctrine and active roadmap. The historical PlatformIO project is under `legacy/`; original `platformio.ini`, `extra_script.py`, `src/main.cpp`, `lib/sintaxes-lib/` and bundled `.pio/libdeps` are preserved. Do not execute `legacy/upload.sh` or connect hardware at initial import. After STF-00-A reviewed toolchain and dependency pinning, build in disposable isolated copy of `legacy/` using the actual PlatformIO environment (`mega`), offline when possible; record exact version and build invocation, `.elf`, `.map`, `avr-size`, `avr-nm --print-size --size-sort`, `avr-objdump -h`. No verified build command/flash recipe supplied yet. Legacy source may not build with current tooling. UART config mismatch 112500 vs 115200, hardcoded IP/MAC, prototype LEDs, no commissioned valve evidence.

Use the archived master review for class-by-class evidence and memory estimates. Entry point static DHT21 pins 40/41, BME280 I2C 0x76/77, DN20 mapped to LEDs 22–24, ENC28J60 UIPEthernet. API locations: `ApplianceMemmoryHandler` registry, `LocalBuffers`, `_4BCPContainer`, `MsgPackHandler`, `CommandsHandler`, `Responses`, `MachineState`, sensor/actuator base and hardware classes; `defines` protocol vocabulary and PROGMEM response templates. Original `newLoop()` resets scratch and handlers; no guarantee of all state reset. 452 B scratch, 880 B GET_DATA temp arrays, ~2288 B declared container estimate; not measured. Follow SD and protected-memory document. Actual hardware interfaces differ from SPI; no guaranteed 20 m SPI. Original diagnostics and flash-resident vocabulary preserved, and LTO/near-PROGMEM constraints documented. Add appliance profile and pin/clock/SD/Ethernet contention analysis before HIL.

Future user documentation under docs: installation/toolchain, appliance profile declaration and immutable capability registry, how to implement sensor/actuator driver with bounded memory, lifecycle & interrupts, 4BCP packet examples/limits/errors, serial/Ethernet framing, state journal/recovery, wiring and safe bench qualification, memory/flash/stack budget, compatibility and release notes. Each milestone must document actual API with compilable examples once implemented; current guide explicitly historical and not a working production recipe.

## 01/12/2026 — STF-00-A1

Initial import publication independently verified at `083d93c1d612e9ab4eddc89580e79cff2015c149`. New bench API and build/upload instructions: [serial bench](integration/serial-bench-v0.md). Native tests pass; AVR compilation and physical board test pending. Read [roadmap](roadmap.md), [database authority](integration/database-authority.md), [IHM](integration/web-ihm-design.md) and [compatibility](integration/compatibility-20261201.md). Old legacy guidance remains archival; no historical execution.

## H01
See [H01 validation](validation/stf-00-a1-h01.md) and updated [serial bench](integration/serial-bench-v0.md), [database authority](integration/database-authority.md) and [roadmap](roadmap.md). Earlier pending-hardware status is historical.

## A2-A evidence collection
Read docs/validation/stf-00-a2-a.md and local historical inventory. AVR: run `make avr-resource-report` at AVR root; two builds without USB, evidence ZIP under runtime/avr-resource. Review reference match and provide ZIP to Web. Core/Web: no legacy application execution. Follow synchronized acceptance and publication gates.

## A2-B compiled evidence review
Read [validation](validation/stf-00-a2-b.md), revision 5 integration and roadmap. Run `make avr-evidence-review EVIDENCE=/absolute/path/A2-o53ou7qh.zip` (no USB/build). Runtime watermark and historical reproduction gaps retained.

## STF-01-A
Run `make protocol-check` at repository root. AVR requires g++ with ASan/UBSan; Core requires javac/java; Web requires 64-bit PHP CLI. All offline, no device, database or dependency downloads. See protocol/4bcp/README.md and docs/validation/stf-01-a.md.

## STF-01-B
Run `make protocol-check` then `make protocol-compatibility` in each repository. No device, service, dependency download or SQL. See docs/validation/stf-01-b.md.

## STF-02-A
Read `docs/validation/stf-02-a.md` and integration revision 8; older continuation gates are historical. Use `make protected-check`; AVR additionally `make avr-protected-core` (objects only).

## STF-02-B1
Read `docs/validation/stf-02-b1.md` and integration revision 9. Use `make scheduled-check`; AVR additionally `make avr-scheduled-evidence` (fresh target build, no upload). Log-first doctrine applies. Older NEXT sections historical.

## STF-02-B2A
Read `docs/validation/stf-02-b2a.md` and integration revision 10. Run `make watermark-check`; AVR replay exact B1 evidence and compile fresh diagnostic image, no upload. Log-first doctrine applies.

## STF-02-B2B
Run `make qualification-check` offline. AVR only: `make avr-b2b-review DIAGNOSTIC=... SCHEDULED=...`; use separate explicit bare-board bench per validation and reviewed external helper. Do not stage before independent physical evidence review.

## STF-03-A
B2B physical and publication gates closed. Read revision 14 and docs/validation/stf-03-a.md. Run `make transport-check`; no firmware/network/DB changes. Use reviewed helper through generate-evidence (two logical ZIPs, multipart <40MB).
