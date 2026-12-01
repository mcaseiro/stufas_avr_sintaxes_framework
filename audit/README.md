# CC-03-A knowledge audit journal

`kb-events.jsonl` is a Git-trackable, append-only, SHA-256 hash-chained event stream. `make kb-index` appends mutations, and SQLite `audit_journal_events` is a rebuildable projection. `make audit-verify` checks the journal chain and SQLite projection; `make audit-rebuild` recreates the projection from the journal. Historical events from the earlier SQLite-only prototype are **not** retroactively authenticated. Initial import of already indexed documents is recorded as a `baseline` event.

Git provenance distinguishes `git_head_at_event` (current parent/baseline at observation) from `commit_sha` (only set when tree was clean). A later commit does **not** retroactively prove an uncommitted event was committed; CC03-B will implement explicit commit reconciliation. Do not edit or reorder the journal. This is an integrity chain, **not a cryptographic signature or tamper-proof external ledger**.

**Limits:** No concurrent cross-machine writes; process lock is local. Filesystem + SQLite operations are not one atomic distributed transaction; journal is written first and the SQLite projection can be rebuilt. The journal is not a substitute for Git review, human commit or push. Do not add secrets to the knowledge base.
