# Codex agent entrypoint
Every new or resumed task MUST run `make bootstrap` first, then read `runtime/bootstrap.md` and the listed doctrine files in order. Verify KB integrity and current Git state. Retrieve relevant indexed knowledge on demand. Never assume all KB files are in active model context. Never commit, push, deploy, or change production without human authorization. Report unsupported capabilities truthfully.


Before invoking Codex for any new or resumed session, the launcher must run
`make bootstrap` followed by `make session-readiness`. A successful readiness
check establishes only filesystem/Git/doctrine consistency, **not** that a
model has read or understood the documents. The agent must explicitly report
its doctrine-reading acknowledgment and unresolved contradictions.

Read the global benchmark and NEXT-action rules as part of the ordered doctrine. For bounded writes use the reviewed committed policy and `make candidate-start`, never the interactive read-only launcher. Record elapsed evidence, exact context path hashes, known failures and unknown measurements. Every report must end with NEXT: actor, milestone, gate, deliverable. Do not treat the candidate ZIP as a CC-KEP archive or canonical overlay. Do not publish from the agent checkout.
