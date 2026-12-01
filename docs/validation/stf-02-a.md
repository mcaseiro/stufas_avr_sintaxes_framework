# STF-02-A local acceptance
Run `make overlay-verify doctor test protocol-check protocol-compatibility protected-check` separately or in order, followed by `make kb-hydrate kb-verify audit-verify doctrine-show bootstrap session-readiness`, `make kb-export ARCHIVE=runtime/stufas-kb.zip`, `make kb-inspect ARCHIVE=runtime/stufas-kb.zip`. Expected 89/66/66 Python tests, 47 docs/events each. Record immediate shell status, no masked pipe failures. AVR `make avr-native`; `make avr-evidence-review EVIDENCE="$PWD/runtime/avr-resource/A2-o53ou7qh.zip"`; `make avr-doctor`; `make avr-protected-core` and retain output. Separate makefile preserves original A2-bound recipe. No upload; actual sizes unmeasured in Web. Verify all shared hashes. Conditional on GREEN stage exact manifest, review, commit/push, fetch and verify clean tree/main=origin/main/fsck and upload complete Git snapshots plus logs. Existing fixture warnings do not override genuine failures.

# STF-02-A protected candidate architecture
AVR owns protocol and candidate capabilities. `protocol/4bcp/protected-capabilities.json` SHA256 `d274c36900f9fb1a1e9679ccc3318697bfc2f5626d5ab5c7a21c4a9b66a9cdc3` replicated byte-identically, hash-pinned by all three consumers. Four known synthetic sensor descriptors and three mock actuator identities; no invented module ID, no physical I/O, no durable acknowledgement, no authorization for physical control. Original grammar, registry, vectors, compatibility, target decoder and serial mock preserved byte-for-byte. Core/Web run a Python capability fixture witness plus existing actual Java/PHP witnesses; no new gateway/application code.

`ProtectedAppliance` is a separate C++11 candidate, private three named state cells; fixed trusted address bindings resolved by explicit switch, no RAM pointer table or input-provided address. Copy and move disabled; no mutable reference/pointer escapes. Public snapshot copies values; invalid lookup clears output. Sensor descriptors are immutable compile-time identities via explicit switch, not hardware readings. `ingest` uses existing bounded decoder, `apply` defensively checks command/count, exact slot membership, unique slots and range before first write. GET_DATA does not mutate. `tick` uses unsigned elapsed time and retains last requested duration when off. Single foreground owner; ISR must not invoke apply/tick or mutate state. No authenticated authorization, GPIO, driver, serial transport or SD implementation. Logical language boundary only, not MPU isolation. C++ caller must supply valid readable buffer of stated length; arbitrary corrupt pointers or memory corruption are not defended against by a parser.

Candidate state object compile-time size cap 40 bytes (not measured peak or total SRAM). Native witness exercises 33 golden plus 12,648 deterministic cases, validates errors and all state values, two instances, copied snapshots, invalid lookup, explicit active-state malformed prefixes and rollover expiry. Each corpus operation is evaluated in a synthetic epoch; expiry is checked in increasing duration order within each epoch, not a real-time trace. Host harness can allocate; scoped decoder and candidate object symbol checks do not prove global heap absence. New `firmware/protected.mk` includes unchanged firmware/Makefile, compiles separate relocatable objects with both debug flags zero, -fstack-usage, size and nm; no link, HEX or flash. Existing mock remains sole hardware-tested historical image. A2 replay remains source-bound and unchanged, not evidence for new candidate. No AVR toolchain or board in Web environment; local AVR object build is mandatory. No stack/runtime global bound established.

## STF-02-B design and qualification gates
Single foreground cooperative loop: sample monotonic uint32 tick once per iteration; service expiry before bounded RX and TX steps. Reject UART errors/partial-frame timeout with discard/resync; no ISR dispatch. One outstanding request; no production pipelining. Capture coherent immutable value snapshot after complete validated dispatch; resumable serializer uses constant flash text and bounded digit scratch, no full JSON copy, one bounded TX quantum gated by UDRE; backpressure must not stop deadline service. Maintain separation of requested/observed/confirmed and uncertainty; mock response durable=false. Define explicit busy/overflow semantics before new live adapter, no silent mutation or success on dropped requests. Prove max loop work with actual timing and injected backpressure, verify compatibility or explicitly version changed behavior. Do not claim that mock timing is a real actuator deadline.

Watermark plan: separate diagnostic-only build, inspect link map and actual stack pointer in controlled startup; reserve explicit guard margin and never overwrite active stack, ISR frames, globals, heap or startup data. Establish fill region from linker symbols and reviewed startup assembly with interrupts disabled; validate exact bounds; scan untouched sentinel low-water mark safely, record measurement uncertainty and false-negative sentinel collisions. Exercise max legal multi-target packet, malformed corpus, expiry rollover, blocked TX, timer interrupts and repeated long run. Record compiler, flags, ELF/HEX, .su, disassembly, static sections, watermark interval, scenario counts and guard margins. Watermark is observed coverage not a worst-case proof; require call-chain/ISR audit and review before 2 KiB total SRAM goal claim. If uncertainty or guard violation stop; no connected physical peripherals. Debug diagnostic must be absent in release symbol gate. Production SD/actuator safety remains STF-04, auth STF-03. No real greenhouse deployment.

## Web execution evidence (this module)

Direct Web-authored, no actual Codex execution. Native-only; no target compiler or board. Measured subprocess wrappers below (seconds), concurrent module runs; do not sum as wall time. Full preparation and publication durations unknown. Initial capability generation used incorrect historical role name, corrected to mock-target before successful build; generation failure duration unmeasured; missing-target invocation 0.00s as rounded GNU time output. Initial hydration with unregistered documents correctly refused in all three; restored original document set, hydrated 42, registered exactly five new documents and hydrated 47. Failed hydration duration unmeasured. AVR initial native witness 2.84s, rerun after active-state rejection witness 2.93s; final timed witness below. Target recipe dry run only; local compilation mandatory.

```text
ELAPSED doctor 0.97
Ran 89 tests in 5.626s
ELAPSED test 6.54
ELAPSED protocol-check 1.68
ELAPSED protocol-compatibility 3.05
ELAPSED protected-check 3.15
ELAPSED kb-hydrate 0.98
ELAPSED kb-verify 0.86
ELAPSED audit-verify 0.76
ELAPSED doctrine-show 0.78
ELAPSED bootstrap 1.04
ELAPSED session-readiness 0.77
ELAPSED avr-native 2.00
ELAPSED avr-evidence-review 0.67
```

Packaging review: initial AVR staged whitespace gate identified trailing blank lines in new KB documents. Corrected in disposable workspaces only, regenerated the five unaccepted journal events from the exact 42-event baseline, revalidated hydration, audit, bootstrap and standalone export. Failed packaging attempt duration unmeasured. Final staged checks mandatory.
