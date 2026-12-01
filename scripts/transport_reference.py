# SPDX-License-Identifier: Apache-2.0
"""STF-03-A offline transport oracle. No I/O, dispatch, key provisioning or actuator authority."""
import hashlib
import hmac
import struct
from dataclasses import dataclass

HEADER = struct.Struct('>4sBBHHHI16s32s')
MAGIC = b'STF3'
VERSION = 1
REQUEST, RESPONSE = 1, 2
MAX_BODY = {REQUEST: 220, RESPONSE: 1024}
TAG_BYTES = 32
MAX_SEQUENCE = 0xFFFFFFFF
REGISTRY = bytes.fromhex('d57f9ce94fec0c6eb8306a9a1d2ba39aa60ab1fb8d8d0877a73ef263b083008e')
DOMAIN = b'STUFAS/transport/v1\x00'
IDLE_MS, TOTAL_MS = 500, 2000

class TransportError(ValueError):
    pass

@dataclass(frozen=True)
class Frame:
    kind: int
    sequence: int
    body: bytes


def credentials(session, key):
    if not isinstance(session, bytes) or len(session) != 16 or not any(session):
        raise TransportError('session identifier')
    if not isinstance(key, bytes) or len(key) != 32 or not any(key):
        raise TransportError('session key')


def encode(frame, session, key):
    credentials(session, key)
    if (type(frame.kind) is not int or frame.kind not in MAX_BODY or
        type(frame.sequence) is not int or not 1 <= frame.sequence <= MAX_SEQUENCE or
        not isinstance(frame.body, bytes) or not 1 <= len(frame.body) <= MAX_BODY[frame.kind]):
        raise TransportError('frame bounds')
    header = HEADER.pack(MAGIC, VERSION, frame.kind, 0, 0, len(frame.body), frame.sequence, session, REGISTRY)
    data = header + frame.body
    return data + hmac.digest(key, DOMAIN + data, 'sha256')


class Reader:
    """Single-direction incremental oracle; terminal on any violation, no resynchronization.

    Time is caller-supplied monotonic milliseconds. Call tick even with no incoming data.
    A frame is returned only after the full authentication tag passes. No body parsing here.
    """
    def __init__(self, session, key, kind):
        credentials(session, key)
        if type(kind) is not int or kind not in MAX_BODY:
            raise TransportError('direction')
        self.session, self.key, self.kind = session, key, kind
        self.buffer = bytearray()
        self.started = self.last = self.clock = None
        self.expected = None
        self.closed = False

    def fail(self, reason):
        self.closed = True
        self.buffer.clear()
        self.expected = None
        raise TransportError(reason)

    def tick(self, now):
        if self.closed:
            raise TransportError('closed')
        if type(now) is not int or now < 0 or (self.clock is not None and now < self.clock):
            self.fail('nonmonotonic clock')
        self.clock = now
        if self.started is not None and (now - self.last >= IDLE_MS or now - self.started >= TOTAL_MS):
            self.fail('frame deadline')

    def feed(self, octet, now):
        self.tick(now)
        if type(octet) is not int or not 0 <= octet <= 255:
            self.fail('invalid octet')
        if not self.buffer:
            self.started = now
        self.last = now
        self.buffer.append(octet)
        if len(self.buffer) == HEADER.size:
            magic,version,kind,flags,reserved,n,seq,session,registry = HEADER.unpack(self.buffer)
            if (magic != MAGIC or version != VERSION or kind != self.kind or flags or reserved or
                not 1 <= n <= MAX_BODY[self.kind] or not seq or session != self.session or registry != REGISTRY):
                self.fail('header mismatch')
            self.expected = HEADER.size + n + TAG_BYTES
        if self.expected is None or len(self.buffer) < self.expected:
            return None
        data = bytes(self.buffer[:-TAG_BYTES]); tag = bytes(self.buffer[-TAG_BYTES:])
        if not hmac.compare_digest(tag, hmac.digest(self.key, DOMAIN + data, 'sha256')):
            self.fail('authentication')
        seq = HEADER.unpack(data[:HEADER.size])[6]
        result = Frame(self.kind, seq, data[HEADER.size:])
        self.buffer.clear(); self.started = self.last = self.expected = None
        return result


class Exchange:
    """One outstanding exchange, exact monotonically increasing request sequence.

    Separate instances at client/server; caller delivers only frames from the authenticated
    Reader for this session. Never retries an uncertain request, never grants physical authority.
    A caller must invalidate both ends on reset/disconnect/deadline and reprovision fresh credentials.
    """
    def __init__(self):
        self.next_sequence = 1
        self.pending = None
        self.closed = False

    def fail(self, reason):
        self.closed = True
        self.pending = None
        raise TransportError(reason)

    def request(self, frame):
        if self.closed or self.pending is not None or frame.kind != REQUEST or frame.sequence != self.next_sequence or self.next_sequence > MAX_SEQUENCE:
            self.fail('request sequence or outstanding exchange')
        self.pending = frame.sequence

    def response(self, frame):
        if self.closed or self.pending is None or frame.kind != RESPONSE or frame.sequence != self.pending:
            self.fail('response correlation')
        self.pending = None
        self.next_sequence += 1
        if self.next_sequence > MAX_SEQUENCE:
            self.closed = True

    def invalidate(self):
        self.closed = True
        self.pending = None
