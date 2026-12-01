PYTHON ?= python3
CC := $(PYTHON) scripts/cc.py
CATEGORY ?= all
QUERY ?= doctrine
ARCHIVE ?= runtime/transfer.zip
.PHONY: help init doctor kb-index kb-verify kb-status kb-search kb-events audit-verify audit-rebuild git-reconcile kb-export kb-import doctrine-show bootstrap session-readiness codex-start codex-resume test git-verify overlay-build
help:
	@echo 'kb-hydrate kb-inspect benchmark-doctor benchmark-web-start benchmark-web-stop benchmark-report codex-doctor candidate-context candidate-start candidate-export overlay-verify overlay-stage'
	@echo 'init doctor kb-index kb-verify kb-status kb-search kb-events audit-verify audit-rebuild git-reconcile kb-export kb-import doctrine-show bootstrap session-readiness codex-start codex-resume test git-verify overlay-build'
init: kb-index bootstrap

doctor:
	@$(PYTHON) --version
	@git --version
	@$(CC) status
kb-index:
	@$(CC) index
kb-verify:
	@$(CC) verify
kb-status:
	@$(CC) status
kb-search:
	@$(CC) search "$(QUERY)"
kb-events:
	@$(CC) events
audit-verify:
	@$(CC) audit-verify
audit-rebuild:
	@$(CC) audit-rebuild
git-reconcile:
	@$(CC) git-reconcile
kb-export:
	@$(CC) export --category "$(CATEGORY)" --output "$(ARCHIVE)"
kb-import:
	@$(CC) import "$(ARCHIVE)"
doctrine-show:
	@$(CC) doctrine
bootstrap:
	@$(CC) bootstrap
session-readiness:
	@$(CC) readiness
# Interactive launch is deliberately opt-in and fail-closed if Codex CLI is unavailable.
codex-start: bootstrap session-readiness
	@command -v codex >/dev/null || { echo 'Codex CLI not installed'; exit 1; }
	@codex --sandbox read-only "Read runtime/bootstrap.md and every doctrine file in its declared order before work. Report context readiness; do not modify files, commit, push or deploy."
# Resume must rebootstrap. Fresh session rather than unsafe blind resume until session ID/rehydration is implemented.
codex-resume: bootstrap
	@echo 'Safe resume currently starts a NEW rehydrated session; native codex resume is not wired yet.'
	@$(MAKE) codex-start
test:
	@$(PYTHON) -m unittest discover -s tests -v
git-verify:
	@$(PYTHON) scripts/workflow.py verify --project "$(CURDIR)" --base "$$(git rev-parse HEAD)"
# Build only from explicitly reviewed full-file changes in a disposable copy.
overlay-build:
	@$(REVIEW_OVERLAY) build --project "$(PROJECT)" --base "$(BASE)" --milestone "$(BENCH_MILESTONE)" --paths "$(OVERLAY_PATHS)" --output "$(OVERLAY_OUT)" --approve "$(APPROVE)"

# CC-PILOT-01 portable developer-controlled lifecycle (no implicit apply/push).
PROJECT ?= $(CURDIR)
BASE ?=
RUN ?=
POLICY ?=
EVIDENCE ?=
APPROVE ?= NO
BENCH_MILESTONE ?=
BENCH_PHASE ?=
BENCH_ATTEMPT ?=
BENCH_RECORD ?=
BENCH_RECORDS ?=
OVERLAY_PATHS ?=
OVERLAY_OUT ?=
WORKFLOW = $(PYTHON) scripts/workflow.py
REVIEW_OVERLAY = $(PYTHON) scripts/review_overlay.py
.PHONY: kb-hydrate benchmark-doctor benchmark-web-start benchmark-web-stop benchmark-report codex-doctor candidate-context candidate-start candidate-export overlay-verify overlay-stage
kb-hydrate:
	@$(CC) hydrate
benchmark-doctor:
	@$(PYTHON) scripts/benchmark.py doctor
benchmark-web-start:
	@$(PYTHON) scripts/benchmark.py web-start --record "$(BENCH_RECORD)" --milestone "$(BENCH_MILESTONE)" --phase "$(BENCH_PHASE)" --attempt "$(BENCH_ATTEMPT)"
benchmark-web-stop:
	@$(PYTHON) scripts/benchmark.py web-stop --record "$(BENCH_RECORD)"
benchmark-report:
	@$(PYTHON) scripts/benchmark.py report $(BENCH_RECORDS)
codex-doctor: benchmark-doctor
	@codex --version
	@codex login status
candidate-context:
	@$(WORKFLOW) context --project "$(PROJECT)" --base "$(BASE)" --policy "$(POLICY)"
candidate-start: codex-doctor
	@$(WORKFLOW) start --project "$(PROJECT)" --base "$(BASE)" --policy "$(POLICY)" --run "$(RUN)" --evidence "$(EVIDENCE)" --approve "$(APPROVE)"
candidate-export:
	@$(WORKFLOW) export --project "$(PROJECT)" --base "$(BASE)" --policy "$(POLICY)" --run "$(RUN)" --evidence "$(EVIDENCE)" --approve "$(APPROVE)"
overlay-verify:
	@$(REVIEW_OVERLAY) verify --project "$(PROJECT)"
overlay-stage:
	@$(REVIEW_OVERLAY) stage --project "$(PROJECT)" --approve "$(APPROVE)"
.PHONY: kb-inspect
kb-inspect:
	@$(PYTHON) scripts/kb_inspect.py "$(ARCHIVE)"

# STF-00-A1 bare-board bench; never an implicit upload.
.PHONY: avr-doctor avr-native avr-mock avr-release-core avr-upload-mock avr-serial-bench
avr-doctor:
	$(MAKE) -C firmware doctor
avr-native:
	$(MAKE) -C firmware native
avr-mock:
	$(MAKE) -C firmware mock
avr-release-core:
	$(MAKE) -C firmware release-core
avr-upload-mock:
	$(MAKE) -C firmware upload-mock PORT="$(PORT)" APPROVE="$(APPROVE)"
avr-serial-bench:
	$(PYTHON) scripts/avr_serial_bench.py --port "$(PORT)" --approve "$(APPROVE)"

# H01: discovery is read-only; optional explicit PORT for automation.
.PHONY: avr-ports avr-serial-console
avr-ports:
	$(PYTHON) scripts/avr_port.py --list
avr-serial-console:
	$(PYTHON) scripts/avr_serial_bench.py --port "$(PORT)" --approve "$(APPROVE)" --console

# STF-00-A2: offline resource evidence only. No USB or legacy execution.
.PHONY: avr-resource-report
avr-resource-report:
	$(PYTHON) scripts/avr_resource_report.py

# STF-00-A2-B: replay exact source-bound evidence; no compiler or device access.
.PHONY: avr-evidence-review
avr-evidence-review:
	@test -n "$(EVIDENCE)" || { echo 'Supply EVIDENCE=/absolute/path/A2-o53ou7qh.zip'; exit 1; }
	$(PYTHON) scripts/avr_review_evidence.py --archive "$(EVIDENCE)"

# STF-01-A offline protocol contract witness; no device or service execution.
.PHONY: protocol-check
protocol-check:
	$(PYTHON) scripts/protocol_check.py

# STF-01-B: offline request/response compatibility; no device or service access.
.PHONY: protocol-compatibility
protocol-compatibility:
	$(PYTHON) scripts/compatibility_check.py

# STF-02-A isolated candidate; accepted uploadable mock remains unchanged.
.PHONY: avr-protected-core
avr-protected-core:
	$(MAKE) -C firmware -f protected.mk protected-core

.PHONY: protected-check
protected-check:
	$(PYTHON) scripts/protected_check.py

.PHONY: scheduled-check
scheduled-check:
	$(PYTHON) scripts/scheduled_check.py

.PHONY: avr-scheduled-evidence
avr-scheduled-evidence:
	$(PYTHON) scripts/scheduled_evidence.py

.PHONY: watermark-check
watermark-check:
	$(PYTHON) scripts/watermark_check.py

.PHONY: avr-b1-review avr-watermark-evidence
avr-b1-review:
	$(PYTHON) scripts/b1_review.py --archive "$(EVIDENCE)"
avr-watermark-evidence:
	$(PYTHON) scripts/watermark_evidence.py


.PHONY: qualification-check
qualification-check:
	$(PYTHON) scripts/qualification_check.py


.PHONY: avr-b2b-review
avr-b2b-review:
	$(PYTHON) scripts/b2b_review.py --diagnostic "$(DIAGNOSTIC)" --scheduled "$(SCHEDULED)"

.PHONY: transport-check
transport-check:
	$(PYTHON) scripts/transport_check.py
