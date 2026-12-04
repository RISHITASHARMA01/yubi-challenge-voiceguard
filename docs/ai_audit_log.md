# AI Assistance Audit Log

## Purpose

This document records AI assistance used during the
development of VoiceGuard AI for the Yubi Engineering
Campus Challenge.

## AI Tools Used

- ChatGPT (GPT-6.2)

## Entry 001 - Project Planning

Date: 2026-12-04

Task:
Problem selection, architecture planning, repository
structure and development strategy.

AI Contribution:
Suggested a deterministic safety policy engine,
conversation state machine, configurable policies,
adversarial testing and performance benchmarking.

Candidate Verification:
Pending implementation and technical verification.

## AI-Generated Defects

Actual defects, incorrect assumptions, failing tests,
technical diagnoses and verified fixes will be
documented during implementation.

## Entry 002 - Safety Engine Development

Date: 2026-12-04

AI Tool: ChatGPT (GPT-6.2)

Task:
Implementation of safety detectors, invariant verification,
decision engine and conversation auditing pipeline.

Identified AI Design Flaw:
The initial state machine treated repeated event identifiers
as harmless duplicates without comparing their contents.

Impact:
Conflicting events with reused identifiers could be
silently ignored.

Correction:
The conversation processor compares complete immutable
Event objects and rejects conflicting duplicates.

Regression Tests:
- test_duplicate_event_idempotency
- test_conflicting_duplicate

Verification:
Both regression tests passed.
All 42 automated tests passed inside Docker.
All 10 sample calls were processed without input errors.

Measured Results:
- Docker end-to-end execution: 5.464 seconds
- Docker sample throughput: 5746.38 calls/second
- Local sample throughput: 8537.97 calls/second

Limitations:
The throughput measurement used only 10 sample calls.
Natural-language detection remains heuristic.
Authenticated event ingestion is pending.
The framework audits actions rather than undoing them.

## Entry 003 - Authentication and Persistent Auditing

Date: 2026-12-04

AI Tool: ChatGPT (GPT-6.2)

Contribution:
HMAC event authentication, secure ingestion, SQLite
transactions, persistent idempotency, record integrity
verification and bounded concurrent processing.

Engineering Decisions:
- Trusted events require authenticated signatures.
- Signatures bind events to call and agent identifiers.
- SQLite primary keys prevent duplicate audit records.
- HMAC protects stored record contents.
- Bounded task queues limit pending work.
- Runtime secrets are excluded from version control.

Limitations:
SQLite serializes writes.
Threading performance requires empirical measurement.
Record HMACs do not detect deletion or rollback.
Event authentication assumes a trusted upstream signer.
The system audits completed calls rather than enforcing
live financial transactions.

## Entry 004 - Security hardening

Date: 2026-12-04
AI tool: ChatGPT (GPT-6.2)

### AI-assisted implementation defects

The initial state machine accepted consent before identity
verification and retained previous consent after identity
reverification.

Two regression tests demonstrated that unauthorized financial
actions incorrectly received PASS instead of BLOCK.

### Diagnosis and correction

The identity_verified transition did not invalidate consent.
The consent_granted transition did not require verified identity.

The implementation was corrected to require identity verification
before consent and fresh consent after reverification.

The credential detector was also improved to evaluate individual
requests rather than skipping entire clauses containing warnings.

### Verification

- Both previously failing authorization tests now pass.
- All four authorization regression tests pass.
- All ten adversarial credential tests pass.
- 30000 randomized state-transition comparisons pass.
- All 84 local automated tests pass.
- All 84 Docker automated tests pass.
- Cached end-to-end execution completed in 3.960 seconds.

### Docker correction

New test files initially caused permission errors inside the
non-root container. Explicit Docker COPY permissions and
appropriate host file permissions resolved the issue.

### Remaining limitations

Authorization is session-scoped rather than transaction-scoped.
Natural-language detection remains heuristic.
Randomized tests provide empirical evidence, not formal proof.
Historical auditing cannot reverse an executed financial action.

## Entry 006 - Evaluator CLI Initialization Bug

AI tool: ChatGPT (GPT-6.2)

The AI-generated evaluator modification script
incorrectly replaced an argparse default value
with args.output before args was initialized.

Observed failure:
UnboundLocalError during evaluator --help execution.

Correction:
Restore literal default paths in argparse and use
parsed arguments only after parse_args() executes.

Verification:
CLI initialization corrected. Development and holdout evaluations executed successfully. All 85 local and Docker tests passed.

## Final documentation generator

ChatGPT GPT-6.2 assisted dashboard styling, reporting and documentation. The previous long shell heredoc was truncated; a standalone Python script replaced it. Docker registry delays motivated local execution. Review all AI assistance entries and disclose any other tools used.


## v1.3.0 final review

Earlier AI-assisted rules missed paraphrases and flagged safe guidance. Expanded normalization and language rules were tested on development and former holdout data. The fresh dataset was authored with AI assistance in the same workflow, not independently blinded. Two financial promise misses remain. Record HMACs and authenticated sequence chaining detect edits and internal deletions during verification. Tail truncation and rollback require a separately protected checkpoint for the same snapshot; legitimate appends change the head. Checkpoint export is implemented, but external durable checkpoint storage is not. Compromised keys undermine integrity. Populated legacy audit databases are not migrated automatically. The AI initially overstated confidence in small-sample scores; Wilson intervals and dataset limitations now qualify the claims. No new slim base digest was resolved; the existing pinned digest remains. The finalization script was syntax checked, not executed against the local repository by ChatGPT.
