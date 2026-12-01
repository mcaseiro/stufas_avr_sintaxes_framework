# STF-00-I — local acceptance and manual publication

Extract ZIP into a new empty directory named `sintaxes_avr_framework` (no wrapper directory inside archive). No `.git` or remote is supplied. Preserve ZIPs outside checkout. Run on Linux (AVR legacy contains case-distinct README names); Python 3.10+ with SQLite FTS5, Git and GNU Make. Do not run legacy scripts, install legacy dependencies or deploy.

```bash
python3 scripts/verify_initial_import.py
make kb-hydrate
make kb-verify
make audit-verify
make bootstrap
make session-readiness
make kb-export ARCHIVE=runtime/stufas-kb.zip
make kb-inspect ARCHIVE=runtime/stufas-kb.zip
```

Use hydrate, not kb-index for unchanged initial documents. Journal was created by pinned tool precommit (unversioned), not attributed to a fictitious Git commit. Runtime cache generated locally and ignored. Read runtime/bootstrap.md, ordered doctrine and knowledge index; readiness does not prove model reading. No real Codex CLI invocation until approved policy and baseline. Upstream CC-KEP tool indexes only its supported categories; integration is nested under contexts/stufas/integration. The actual export/inspect profile is the pinned implementation, not the broader draft specification; no claim of full protocol conformance.

The unchanged upstream benchmark suite requires an existing Git HEAD for two tests. Run `make test` after the local initial commit and before push (or in a disposable copy with a test-only HEAD). GNU `/usr/bin/time` is also required. Only after human review of omissions and public license/secret gate in docs/provenance/README.md:

```bash
git init -b main
python3 scripts/verify_initial_import.py --stage --approve YES
git diff --cached --stat
git diff --cached --check
git status --short
# Historical whitespace warnings from unchanged code are reviewed, not auto-fixed.
git commit -m "chore(stufas): preserve historical avr baseline and install Codex knowledge infrastructure"
make test
git remote add origin YOUR_NEW_REPOSITORY_URL
git push -u origin main
git fetch origin
git rev-list --left-right --count origin/main...HEAD
git status --short
git fsck --full
make kb-hydrate
make bootstrap
make session-readiness
```

The staging helper installs local `.git/info/attributes` to prevent legacy nested Git attributes from transforming raw bytes, and checks every staged blob ID/mode against raw bytes. Preserve this local attribute file in full Git snapshots; for fresh clones apply the same attributes before any legacy staging. Do not edit archived files. Manifest staging is explicit and uses literal paths (including legacy files ignored by historical .gitignore); no generated cache or foreign `.git`. Inspect original binaries/vendor assets, license and sensitive data before public push; if exclusions need changes, stop and request reviewed replacement manifest rather than editing silently. `git diff --cached --check` may flag original whitespace; document actual result without rewriting archival bytes. Remote is yours to set. If any integrity/test gate fails, stop. Do not force push. `git status` must be clean and rev-list 0 0. Then create canonical archive (from this repository):

```bash
OUT="$HOME/Downloads/sintaxes_avr_framework-source-$(date +%Y%m%d-%H%M%S).zip"
test -z "$(git status --porcelain)" || exit 1
zip -qr "$OUT" .git
git ls-files -z | xargs -0 -r zip -q "$OUT"
unzip -t "$OUT" | tail -1
sha256sum "$OUT"
```

Upload resulting ZIP and paste acceptance, commit/push and Git verification outputs. Record monotonic elapsed times for Web preparation, Codex (not run), Web review, local acceptance and publication as defined by pinned benchmark doctrine; historical unknowns not zero. Do not execute `make overlay-stage` for initial import (no prior HEAD); future overlays use canonical CC_OVERLAY_MANIFEST generated against accepted base.

NEXT: Developer — accept and publish STF-00-I for all three, then upload complete Git archives. Web — verify canonical snapshots and define STF-00-A. Codex — execute only separately approved policy in disposable checkout; Web reviews candidate; developer accepts/publishes.
