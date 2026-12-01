# A2-A accepted; A2-B review delivery

01/12/2026: all four uploaded archives independently verified CRC/SHA, three HEAD=origin/main (local refs, no live fetch), clean worktrees, fsck and counts. Developer reports 69/53/53 tests 0.965/0.937/0.930 s, 27 documents/events per repo, native sanitizer and double build PASS. SQLite fixture ResourceWarning nonfatal.

| Module | Accepted HEAD | Files | ZIP SHA256 |
|---|---|---:|---|
| AVR | 89bb62edafd8444bfe25ca5f09c5d2c370fca806 | 910 | d5c162d616e76da51f31767a9141ee26822474391bac6a6fd6c7803a611d9e0d |
| Core | 64c99ba57f24e4966bcdb778f9ea4c47951069a7 | 170 | 6cf75e2d4eafa697100f688e1a8aa0b7301ba5c22bfc23ce65275b2ea23861a9 |
| Web | 297fc8797640846056bc4cfcd5e967ad82474fe1 | 3036 | f3e83291d05790042ec3007b7c2ff5e725ee4e7b292fc3be0b54da4a3aa89726 |

A2-o53ou7qh.zip SHA 48e675c1d4e464e63372abcd8f3b2890eb5faa91049ab6df942663ff142f1957. Two fresh local builds match accepted physical H01 HEX; same ELF, normalized disassembly identical; map paths differ. All nine collected source hashes match A2-A. 3582 flash, 262 static SRAM, release decoder object 1128 text, max .su frame 78. Reviewed decoder foreground 147 B (Reader::id tail jump reuses PC), timer conservative +10 = 157 B, not measured peak or proven global bound. No C++ or wire changes. A2-B offline evidence replay, compiled path review, watermark design; historical build gap explicitly deferred, watermark implementation/physical measurement in STF-02. Developer must accept scoped gaps before STF-01. No production waiver. Legacy GitHub warnings Core 9 (1 critical), Web 63 (5 critical); no exact advisories/clearance. Preserve old sources/locks; no legacy execution, network, DB, real devices. No actual Codex CLI invocation; direct Web review. Missing timing scopes unknown.

# A2-B actual AVR compiled-path review

Reviewed A2-o53ou7qh.zip, SHA256 48e675c1d4e464e63372abcd8f3b2890eb5faa91049ab6df942663ff142f1957. Both actual build HEX files match H01 cb045ad40e45369c7f71a2b88a8b04e95a14f0a34dccc9df1644424522517332; ELF SHA f5016c4aa0392756e458880a164bb651eac68b884ef9cfa53e2252cf87cc6833 identical. Maps differ in build path; disassemblies identical except filename. Replay checks pinned archive, all artifact and nine source hashes, ELF32 AVR section headers and checksummed HEX bytes equal actual .text, and compiler frame/section reports. Collection recorded dirty H01 HEAD; inputs match published A2-A. This is developer evidence, not signed attestation or new independent AVR compilation. Build command elapsed 0.329584 and 0.329172 s; total collection time unknown. GCC AVR 16.2.0, avr-libc 2.2.1-1, Binutils 2.47, avrdude 7.1+dfsg-4.

## Static and flash placement

| Region | Inclusive AVR address | Bytes |
|---|---|---:|
| SerialFrame | 0x0200..0x02E6 | 231 |
| MockAppliance | 0x02E7..0x0301 | 27 |
| milliseconds | 0x0302..0x0305 | 4 |
| Available before stack | 0x0306..0x21FF | 7930 |
| Near PROGMEM | 0x00E4..0x01CB | 232 |
| Trampolines | 0x01CC..0x01D3 | 8 |
| Linked flash .text | 0x0000..0x0DFD | 3582 |

ELF data VMA offset 0x800000 is not physical address. .data=0, .bss=262, no .noinit; debug sections not flashed. Startup initializes SP=0x21FF, clears BSS, calls constructor through __tablejump2__ (tail EIJMP, no push in constructor) then main. Near text uses LPM; linker map asserts __progmem_end <= 0x10000, actual 0x01CC. Future far flash/EIND/RAMPZ and trampoline checks mandatory. Release object text 1128, data/bss zero; not complete release image. No legacy build claim.

## Compiled frames and transfers

| Routine | Entry (byte address) | .su bytes | Instruction accounting |
|---|---:|---:|---|
| main | 0x0C9C | 3 | entry return PC, no push |
| feed | 0x0B08 | 17 | 14 pushes + 3 PC |
| request | 0x0994 | 38 | 12 pushes + 23 local + 3 PC |
| decode | 0x02D2 | 78 | 18 pushes + 57 local + 3 PC |
| Reader::id | 0x0298 | 3 | no push, tail JMP 0x02CA to number |
| Reader::number | 0x0222 | 11 | 8 pushes + 3 PC |
| frame tick | 0x0A72 | 15 | 12 pushes + 3 PC |
| appliance tick | 0x080E | 7 | 4 pushes + 3 PC |
| response | 0x085A | 11 | 8 pushes + 3 PC; restores then tail JMP text |
| sample | 0x0756 | 13 | 10 pushes + 3 PC; tail EIJMP writer after restores |
| serializer number | 0x06B0 | 24 | 11 pushes + 3 RCALL .+0 (9 B) + push r0 + 3 PC |
| text | 0x068A | 7 | 4 pushes + 3 PC; EICALL writer |
| error | 0x07DC | 6 | 3 pushes + 3 PC; tail JMP text |
| send | 0x0C48 | 3 | no push, polled UART |
| __udivmodsi4 | 0x0DA6 | absent | 3 PC, no pushes/calls/SP adjustments |
| timer ISR | 0x0C56 | 10 | six pushes incl SREG + 3 hardware PC = 9; conservative 10 retained |

The foreground .su reports include three-byte return addresses (verified against prologues); do not double count. RCALL .+0 is local allocation, not recursive call. Reader::id tail jump reuses existing return PC. now/abort/reset/signed_number are inlined in the reviewed code. Trusted callback bound by main to send via trampoline 0x01D0; no external pointer. Timer vector 17 at 0x44 is only implemented normal ISR, no nested SEI/calls in ISR. Other vectors default to reset path. One-byte ISR discrepancy retained rather than attributing to undocumented compiler behavior.

- Main -> feed -> request -> decode -> number (direct or via tail id): 3+17+38+78+11 = 147 B foreground; +10 = 157 B conservative timer-inclusive subtotal. Call sites 0x0D62, 0x0C34, 0x09D8, 0x0608, id calls 0x03A2 etc.
- Main -> feed -> request -> response -> sample -> serializer number -> division helper OR send: 3+17+38+11+13+24+3=109 B; +10=119 B. Helper and writer sequential, not nested.
- Main -> feed -> tick -> error -> number -> helper OR send: 3+17+15+6+24+3=68 B; +10=78 B. Tail transfers replace rather than accumulate frame.

These are reviewed paths for this exact build under normal startup, one nonnested ISR, trusted callback and intact state. Not a formal global bound, not hardware peak or production worst-case. Static + largest reviewed subtotal = 419 B; 7773 B remainder conditional arithmetic, not guaranteed free memory. Bootloader, unexpected fault/reset/interrupt, future peripherals and heap not covered. Local-label symbol sizes can be misleading. Historical 2288 B arena and 880 B response estimates refer to different scope, not measured percent improvements.

## Remaining engineering gaps

Foreground tick and synchronous polled UART output may delay local expiry; RX may overrun during transmission. Existing mock tests do not qualify real-time deadlines. Before actuation, nonblocking output, bounded scheduling, missed-tick/fault handling, independent safe state and HIL required. No authentication or SD persistence in v0. No GPIO actuation authorized.

Watermark design only: separate explicitly gated diagnostic profile in STF-02, after formal registry; existing v0 and release decoder unchanged. Establish exact startup stage, linker static end including .noinit/instrumentation, SRAM top and current SP. Use audited startup assembly/leaf routine with interrupts disabled, no calls or stack allocation while painting. Leave explicit reserve below current SP, prove nonoverlap with live stack and static objects; no heap or externally supplied addresses. Record painted interval, unpainted reserve and lowest changed address separately. Repeat canary patterns (possible same-value writes), combine with static call evidence; safe bounded scan and scanner overhead accounting. Distinct probe-only profile/query, no raw memory dumps. Compare instrumentation ELF/map/.su/HEX to v0, no release overhead. Isolated guarded physical test max length, all targets, invalid/truncated/oversize, timeout, rollover, repeated output and ISR, idle baseline. Never treat observed watermark as global proof. Preserve SD logical last-valid state rather than raw SRAM. Actual implementation/measurement mandatory later, no waiver.

Historical reproduction explicitly deferred: unpinned PlatformIO toolchain, archived dependencies and scripts, no reviewed offline package set. Preserve legacy byte-for-byte, no execution/network. Scope acceptance records this as an unresolved gap, not a passing historical build.

## NEXT
Developer: apply exact A2-B overlays on accepted A2-A bases, verify tests/KB/shared hashes and run make avr-evidence-review EVIDENCE=/absolute/path/A2-o53ou7qh.zip at AVR root. Accept scoped historical-build and watermark gaps, review license/secret publication gate. Conditional on GREEN exact stage, commit/push all three, verify clean HEAD=origin/main/fsck and upload three full Git snapshots. Web verifies and prepares STF-01-A formal registry/grammar/golden vectors; Codex only authorized disposable candidate; Web review/coordinated overlays; developer acceptance/publication. No upload or DB/legacy execution in A2-B.
