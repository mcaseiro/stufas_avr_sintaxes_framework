"""CC03-A append-only, hash-chained KB event journal (stdlib only)."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import uuid

ZERO = "0" * 64

class AuditError(ValueError):
    pass

def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")

def digest(data):
    return hashlib.sha256(data).hexdigest()

def load(path):
    path = Path(path)
    if not path.exists():
        return []
    events = []
    previous = ZERO
    seen = set()
    with path.open("rb") as f:
        for number, raw in enumerate(f, 1):
            if not raw.endswith(b"\n"):
                raise AuditError(f"Incomplete journal line {number}")
            try:
                event = json.loads(raw)
            except (UnicodeError, ValueError) as exc:
                raise AuditError(f"Invalid journal line {number}") from exc
            if not isinstance(event, dict):
                raise AuditError(f"Invalid journal object at line {number}")
            checksum = event.get("event_hash")
            body = {k:v for k,v in event.items() if k != "event_hash"}
            if event.get("previous_hash") != previous or checksum != digest(canonical(body)):
                raise AuditError(f"Journal hash-chain mismatch at line {number}")
            if event.get("event_id") in seen:
                raise AuditError(f"Duplicate event id at line {number}")
            if event.get("sequence") != number:
                raise AuditError(f"Sequence mismatch at line {number}")
            seen.add(event["event_id"])
            previous = checksum
            events.append(event)
    return events

def append(path, changes, git_head, git_state):
    """Append and fsync before syncing the SQLite projection. Caller holds writer lock."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    prior = load(path)
    prev = prior[-1]["event_hash"] if prior else ZERO
    seq = len(prior)
    new = []
    for action, document, old_hash, new_hash in changes:
        seq += 1
        body = {
            "schema": "CC-KB-AUDIT-1", "sequence": seq,
            "event_id": str(uuid.uuid4()),
            "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            "action": action, "document": document,
            "old_sha256": old_hash, "new_sha256": new_hash,
            "git_head_at_event": git_head, "git_state_at_event": git_state,
            "commit_sha": git_head if git_state == "committed" else None,
            "previous_hash": prev,
        }
        event = dict(body, event_hash=digest(canonical(body)))
        new.append(event)
        prev = event["event_hash"]
    if new:
        with path.open("ab") as f:
            for event in new:
                f.write(canonical(event) + b"\n")
            f.flush()
            os.fsync(f.fileno())
        fd = os.open(str(path.parent), os.O_RDONLY)
        try: os.fsync(fd)
        finally: os.close(fd)
    return prior + new

def project(conn, events):
    conn.execute("""CREATE TABLE IF NOT EXISTS audit_journal_events (
        sequence INTEGER PRIMARY KEY, event_id TEXT NOT NULL UNIQUE,
        event_hash TEXT NOT NULL, document TEXT NOT NULL, action TEXT NOT NULL,
        git_head TEXT, git_state TEXT NOT NULL, payload TEXT NOT NULL)""")
    with conn:
        conn.execute("DELETE FROM audit_journal_events")
        conn.executemany("INSERT INTO audit_journal_events VALUES(?,?,?,?,?,?,?,?)", [
            (e["sequence"], e["event_id"], e["event_hash"], e["document"],
             e["action"], e["git_head_at_event"], e["git_state_at_event"],
             canonical(e).decode("utf-8")) for e in events
        ])

def verify_projection(conn, events):
    try:
        rows = conn.execute("SELECT sequence,event_hash FROM audit_journal_events ORDER BY sequence").fetchall()
    except sqlite3.OperationalError:
        return False
    return rows == [(e["sequence"],e["event_hash"]) for e in events]
