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
