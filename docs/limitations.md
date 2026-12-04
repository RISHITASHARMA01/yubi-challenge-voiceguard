# Limitations

- No audio transcription, diarization or acoustic analysis.
- Pattern-based detection can miss paraphrases, multilingual content and contextual violations.
- Synthetic AI-assisted evaluation is not independent production validation.
- Consent is not bound to every transaction amount, account or product.
- BLOCK is an audit recommendation, not retroactive enforcement.
- SQLite serializes writes; evaluate partitioning, durable queues and a production database at higher volume.
- Record HMACs and authenticated sequence chaining detect edits and internal deletions during verification. Tail truncation and rollback require a separately protected checkpoint for the same snapshot; legitimate appends change the head. Checkpoint export is implemented, but external durable checkpoint storage is not. Compromised keys undermine integrity. Populated legacy audit databases are not migrated automatically.
- Local dashboard is not an authenticated multi-tenant service.
- Docker registry delays can exceed the setup target; local execution avoids downloads.
- Benchmark reports may lack embedded source-commit and policy-version provenance.


## v1.3.0 update

Record HMACs and authenticated sequence chaining detect edits and internal deletions during verification. Tail truncation and rollback require a separately protected checkpoint for the same snapshot; legitimate appends change the head. Checkpoint export is implemented, but external durable checkpoint storage is not. Compromised keys undermine integrity. Populated legacy audit databases are not migrated automatically.
