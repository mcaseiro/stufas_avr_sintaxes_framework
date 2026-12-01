# STF-00-A1 — bare ATmega2560 serial-only bench

New `firmware/` is a minimal GNU C++11 core plus optional bare-metal AVR mock adapter; `legacy/` stays byte-identical. This is the first bounded implementation, not a repair in place or proof of full historic integration. No Arduino, external peripherals, SD, Ethernet, bootloader change, network calls or actuator GPIO. Assumes an Arduino Mega-compatible ATmega2560, 16 MHz, USB UART0, wiring/STK500v2 bootloader. Bare MCU with different clock/programmer needs a separately reviewed upload recipe; no fuse/bootloader changes. Disconnect external equipment. Explicit device node and approval for upload/serial tests; upload replaces existing sketch. Do not use on live equipment.

## Profiles

| Target | Flags | Output |
|---|---|---|
| `make avr-native` | both 1 for native mocks, both 0 for decoder object | sanitizer-native tests + non-debug symbol gate |
| `make avr-mock` | `SERIAL_DEBUG=1`, `DEBUG_WITH_MOCK_OBJECTS=1` | ELF/map/HEX/.su, static size report, no actual sensors |
| `make avr-release-core` | both 0 | reusable static archive, decoder object and size/symbol report, not a flashable production image |

Flags correspond to true/false, compile-time. `mock.hpp` refuses compilation if either is not 1. Release excludes all mock/serial source files; native object symbol check tests lack of mock/heap symbols. Release deployment intentionally unavailable until real hardware/SD and safety architecture passes qualification. The user may build without overhead today, but there is not yet a legitimate non-debug appliance image. No hardware memory protection claims.

## Protocol and transport

Use only this provisional bench profile `mock-serial-v0`: 115200 nominal baud, 8N1, host sends binary `53 34` + two-byte big-endian payload length (1..220) + exactly that many MessagePack bytes. One outstanding request; wait for response newline before next. No pipelining on AVR UART while response is written. 500 ms inter-byte timeout for partial frames, invalid length enters discard-until-500-ms-idle. No CRC/authentication/replay protection; not the final 4BCP transport, no live use. Original TCP framing remains to be implemented in STF-03. UART parity/framing/overrun errors discard frame; wait idle before retry. Leading noise before magic ignored. Raw payload grammar: fixmap; first tuple CE `FFFF0001` -> CE command, last CE `FFFF0013` -> C3 true; no trailing bytes. GET_DATA CE `FFFF0021` only two tuples. SET_ACTUATOR CE `FFFF0801`, 1..3 unique DN20 targets `FFFF2001..3`, each fixmap2 with CE `FFFFF001` boolean and CE `FFFFF002` unsigned integer (positive fixint/CC/CD/CE); arg order may vary, target duplicate rejected. On duration 1..600000 ms, off duration 0..600000 ms, no automatic re-enable; units/limit proposed bench-only due legacy conflicting comments. GET_STATE and other historical vocabulary intentionally unsupported. Full parse before mock mutation, no generic heap or pointer from wire. Intent clears on parse failure. Private mock states expire via unsigned elapsed time; no durable journal. Response is streamed newline JSON with `profile`, `ok`, `durable:false` on success, 4 deterministic sensor readings (centi-C, centi-percent), 3 actuator IDs and simulated states. No claim of historical JSON response compatibility. Errors `1` length, `2` grammar, `3` unsupported, `4` device, `5` duplicate, `6` range, `7` timeout. Example GET payload `82 CE FF FF 00 01 CE FF FF 00 21 CE FF FF 00 13 C3` (17 bytes), prepend `53 34 00 11`. Sensor IDs from legacy headers; fixed readings test negative temp and 100% humidity without `dtostrf` overflow.

## Developer usage (Debian)

Inspect actual board and USB node (`ls -l /dev/serial/by-id/`, `ls -l /dev/ttyACM* /dev/ttyUSB*` as applicable). Install toolchain as administrator if absent: `sudo apt install gcc-avr avr-libc binutils-avr avrdude g++ make python3-venv`. Record `dpkg-query -W gcc-avr avr-libc binutils-avr avrdude`; first local versions become candidate pin only after review. Use normal user with serial port group access (typically dialout; re-login after group change); no chmod 777 or root serial client. No USB permission workarounds. Make targets at repository root:

```bash
make avr-doctor
make avr-native
make avr-mock
make avr-release-core
# replace explicit port with the actual verified bare-board device
PORT=/dev/ttyACM0
make avr-upload-mock PORT="$PORT" APPROVE=YES
python3 -m venv runtime/serial-venv
runtime/serial-venv/bin/python -m pip install pyserial==3.5
make avr-serial-bench PORT="$PORT" APPROVE=YES PYTHON="$PWD/runtime/serial-venv/bin/python"
runtime/serial-venv/bin/python scripts/avr_serial_bench.py --port "$PORT" --approve YES --console
```

Console commands `get`, `on 2000`, `off`, `hex 82...`, `quit`; only mocks. Binary requests cannot be sent as plain text in minicom. No other serial terminal open during script. The runner resets input after opening/bootloader wait; if board does not reset and initial state fails, manually reset isolated board, then retry and retain failed log. Bench checks fragmented packet, four sensors, on/off, invalid execute no mutation, expiry, truncated timeout and oversize recovery. No SD persistence, sensors, network or physical outputs tested. Record complete toolchain/version/output, `.elf`, `.map`, `.su`, HEX digest, static `.data/.bss/.noinit`, flash and serial test output. `make avr-mock` fails if static bench SRAM exceeds 2048 or flash text+data exceeds 65536; this is conservative provisional bench limit, not proof of 2 KiB appliance compatibility or peak stack. Stack usage files and ISR contribution require subsequent actual peak watermark/analysis. Do not advance if build, upload or serial acceptance fail; do not use alternate programmer/fuse flags blindly.

## New framework API

`stufas::decode(bytes,length,intent)` accepts caller-owned bounded bytes and returns typed `Error`; only successful parse provides `Intent` with `command()`, `count()`, bounds-checked `operation()` copy. No dynamic storage or device ownership. `MockAppliance::request()` owns mock state privately; `SerialFrame` holds one fixed 220-byte ingress buffer and reference bound during construction. `WriteByte` is a trusted compile-time callback for streaming output. All mocks are excluded from release-core. Real driver registry, authentication, durable state manager and real communication remain pending. The decoder is deliberately reusable by future drivers, but the public `Intent` type alone is not an authorization token. No production execution implementation yet.

## H01 corrected host usage (supersedes earlier explicit example)

After normalizing future-dated files, run `make avr-native`, `make avr-mock`, `make avr-release-core`. Section output is `avr-size -A`; budget still enforced by avr_memory_gate.py. Run `make avr-ports` to list candidates without opening them. `make avr-upload-mock APPROVE=YES` prompts for a USB device even if only one is detected. `make avr-serial-bench APPROVE=YES PYTHON="$PWD/runtime/serial-venv/bin/python"` and `make avr-serial-console APPROVE=YES PYTHON="$PWD/runtime/serial-venv/bin/python"` prompt independently. Use explicit `PORT=/dev/serial/by-id/usb-1a86_USB_Serial-if00-port0` if verified on this machine, or the selected ttyUSB/ttyACM device; alias not unique hardware identity. If non-interactive, explicit PORT is required. Replug only when serial operations are stopped; verify selected isolated board, check dialout permissions. No actual port opened by discovery. No production upload. Display-only `id`, `module_id`, `device_id`, `sensor_id`, `actuator_id`, `command_id`, `argument_id`, `4bcp_id`, `_4BCP_UUID` fields in the reserved FFFF namespace are formatted `0xFFFF....` in human output; wire JSON numbers and internal comparisons unchanged. Module identity is not returned by mock v0. Interactive TX prints raw hexadecimal payload bytes.
