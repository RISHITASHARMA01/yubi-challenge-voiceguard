# Threat Model

Assets: authorization state, audit records, policy configuration, signing keys and conversation privacy.

| Threat | Mitigation |
|---|---|
| Forged verification or consent | Authenticated system events |
| Event tampering and cross-call replay | HMAC bound to event, call and agent |
| Conflicting duplicates | Payload comparison and transactional uniqueness |
| Consent bypass | State-machine invariants |
| Credential solicitation and injection | Heuristic detectors |
| Audit modification | Record HMAC |
| Raw transcript exposure | Transcript omitted from findings |
| DOM injection | Text-based DOM rendering |
| Unbounded pending tasks | Bounded queue |

Trust assumptions: signing keys, upstream identity provider, local filesystem and policy administrator. Residual risks include compromised keys, false upstream events, detector evasion, metadata privacy, tail truncation/rollback without an external checkpoint and resource exhaustion. Production needs independent security validation.


## v1.3.0 update

Record HMACs and authenticated sequence chaining detect edits and internal deletions during verification. Tail truncation and rollback require a separately protected checkpoint for the same snapshot; legitimate appends change the head. Checkpoint export is implemented, but external durable checkpoint storage is not. Compromised keys undermine integrity. Populated legacy audit databases are not migrated automatically.
