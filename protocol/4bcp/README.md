# 4BCP registry and mock-serial-v0 contract (STF-01-A)

AVR is the sole registry owner. `registry.json` preserves all 28 assigned identifiers from the archived AVR headers and Web map, including exact historical spellings. An identifier is four bytes (32 bits), represented by eight uppercase hex digits prefixed `0x` for human display. On binary requests it is always MessagePack `CE` plus four big-endian bytes. Numeric JSON response identifiers remain unsigned values; never interpret them as addresses or signed Java ints. Registry membership does not imply physical presence, authorization or support. `historical-only` entries cannot be used as commands/targets in this profile. Module IDs are not returned by the mock; do not invent one. Core and Web carry immutable, hash-pinned consumer copies of these two JSON files, not independent authorities. No changes to current C++ source, wire or compiled resource evidence.

## Normative bounded request grammar

The following is a byte grammar, not a generic MessagePack parser. Juxtaposition means concatenation; `ID(x)` is CE followed by x as unsigned big-endian 32 bits. `U` is positive fixint 00..7F (including zero), CC + 1 byte, CD + 2 bytes or CE + 4 bytes, including nonminimal encodings. `B` is C2 or C3. All maps are fixmaps. No arrays, strings, signed/float values, extensions, MAP16, arbitrary nesting or trailing bytes.

```
GET = 82 ID(FFFF0001) ID(FFFF0021) ID(FFFF0013) C3
SET = (83|84|85) ID(FFFF0001) ID(FFFF0801) TARGET{1..3} ID(FFFF0013) C3
TARGET = ID(FFFF2001|FFFF2002|FFFF2003) 82 (STATE DURATION | DURATION STATE)
STATE = ID(FFFFF001) B
DURATION = ID(FFFFF002) U
```

SET map count equals target count + 2; targets unique, arguments exactly once each. Target order retained in intent, argument order arbitrary. Duration milliseconds: on 1..600000, off 0..600000 inclusive. Off with nonzero duration is accepted and remains off; expiry leaves last requested duration in mock state. This is bench-only semantics, not a production timing policy. Maximum accepted payload 220 bytes; syntactically valid SET is at most 83 bytes (17 + 3*22). Command first and execute true last are mandatory. No `FFFF0002` wrapper or module identity in this profile. GET_STATE/GET_PROCESS_FLOW remain unsupported. Successful decode returns typed command and ordered operations (slot 0..2, boolean, duration); any decode failure clears prior intent. Validate all targets before applying any mock state; no pointer/address input. Decoder errors in evaluation order (not universal precedence for multi-fault packets): 1 length (null/empty/>220), 2 grammar, 3 unsupported command after valid first tuple, 4 disallowed device, 5 duplicate target or argument, 6 range. 7 timeout is transport-only, not a decoder result. Legacy numeric error codes are separate; do not reinterpret them.

UART profile: 115200 nominal 8N1, frame `53 34` + 2-byte BE payload length + payload; 1..220, 500ms inter-byte timeout, discard invalid length until idle, one outstanding request, newline JSON response. No CRC/authentication/replay protection, no pipelining or real operation. UART hardware error aborts frame; mock timeout/expiry are not qualified real-time deadlines. Successful response profile `mock-serial-v0`, `ok:true`, `durable:false`, four fixed synthetic readings and three simulated actuator states. Sensor temperature centi-C and humidity centi-percent; values may be negative for temperature, humidity 0..10000. BME280 pressure is not represented by this mock. Failure response `ok:false,error:1..7` without state; do not infer physical actuation, durable acknowledgement or module identity. Host formats known identifier fields as hex, not other numbers. Historical JSON and protocol variants are evidence, not supported extensions.

`vectors.json` binds exact registry SHA and contains byte-level golden positive and negative cases with expected decoder results and typed intentions. Empty and oversize fixtures are decoder tests, not instructions to send to live hardware. Transport tests remain in accepted native suite; additional consumer decoders/framing and profile compatibility work in STF-01-B/03. No production protocol claim.
