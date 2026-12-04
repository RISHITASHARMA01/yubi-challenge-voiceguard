# Architecture

JSONL ingestion validates calls and events. HMAC-SHA256 binds trusted events to call, agent, event, sequence, speaker, type and payload. The processor rejects conflicting duplicates, invalid sequences and post-termination events. Each call has independent state. Invariants are evaluated before applying state transitions. Identity verification and fresh consent are required for financial actions; revocation and re-verification invalidate consent. Untrusted events cannot grant authority.

Normalized language detectors identify credential requests, misleading financial promises, threats and prompt injection. Policy findings are deduplicated by policy/event. Risk = 100 × (1 − product(1 − severity weight)), with weights 0.10, 0.35, 0.70, 1.00. This is a heuristic, not a probability. Critical findings recommend BLOCK.

SQLite WAL and transactions enforce call uniqueness. Input fingerprints distinguish retries from conflicting submissions. Record HMACs and authenticated sequence chaining detect edits and internal deletions during verification. Tail truncation and rollback require a separately protected checkpoint for the same snapshot; legitimate appends change the head. Checkpoint export is implemented, but external durable checkpoint storage is not. Compromised keys undermine integrity. Populated legacy audit databases are not migrated automatically. A bounded thread-pool queue emits results in input order. Per-call state uses O(E) memory for E events; runtime depends on transcript length and regex behavior. Benchmark latency collection uses O(N) memory. SQLite serializes writes.

The local dashboard audits single messages; CLI handles multi-event calls. Production requires authenticated interfaces, durable queues and key management.


## v1.3.0 update

Record HMACs and authenticated sequence chaining detect edits and internal deletions during verification. Tail truncation and rollback require a separately protected checkpoint for the same snapshot; legitimate appends change the head. Checkpoint export is implemented, but external durable checkpoint storage is not. Compromised keys undermine integrity. Populated legacy audit databases are not migrated automatically.
