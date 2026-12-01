# STF-00-I validation — Sintaxes AVR Framework

Prepared on 2026-11-30T23:36:19-03:00 (runtime wall-clock observation). No actual Codex CLI or application execution. Source archive CRC and admitted byte comparisons passed: 792 files; 0 excluded. Pinned infrastructure equality passed; upstream 53 tests pass. Independent 53 tests pass in a disposable copy with an empty test-only Git HEAD; initial unversioned attempt (AVR) failed two benchmark tests requiring HEAD. Test-only commit is not delivered and not a project baseline. Fresh journal 12 events (unversioned/no commit attribution).

| Command | Exit | Measured wall seconds |
|---|---:|---:|
| `make kb-index` | 0 | 0.839 |
| `make test` | 0 | 5.777 |
| `make kb-hydrate` | 0 | 0.743 |
| `make kb-verify` | 0 | 0.665 |
| `make audit-verify` | 0 | 0.616 |
| `make bootstrap` | 0 | 0.769 |
| `make session-readiness` | 0 | 0.709 |
| `make kb-export ARCHIVE=runtime/stufas-kb.zip` | 0 | 0.632 |
| `make kb-inspect ARCHIVE=runtime/stufas-kb.zip` | 0 | 0.712 |

First unversioned AVR test attempt: 53 tests, 2 errors (HEAD prerequisite); test runner reported 4.680 s. Corrected procedure uses disposable HEAD and no upstream code changes. Timing scope: local subprocess wall intervals only, not Web compute or human acceptance; Codex implementation not run, Web request boundary and future publication unknown. Product compilation, hardware and network tests not run; no public license/security clearance. Actual export profile inspected successfully; not full draft protocol compliance.

NEXT: developer review, verify and publish; Web verify three snapshots before next approved task.
