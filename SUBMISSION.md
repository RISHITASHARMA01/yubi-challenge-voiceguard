# Problem 4 — AI Voice Agent Safety & Invariant Verification

Candidate: Rishita Sharma
Institution: VIT Bhopal University
Roll number: 23BCY10121
Repository: https://github.com/RISHITASHARMA01/yubi-challenge-voiceguard
Target implementation commit: a86cbff6e25b5549e4c7be7d94ad2f531fd154a7
Submitted SHA: final HEAD (documentation-only change after implementation).

## 1. Problem Definition
Autonomous financial voice agents can solicit credentials, misrepresent products or initiate unauthorized actions. VoiceGuard audits transcripts and structured events against configurable policies and authorization invariants, targeting 100,000 daily calls.

## 2. Solution Approach
Validated calls pass through authenticated event ingestion, state tracking and language detection. An OTP request triggers a critical finding; an unauthorized financial action triggers invariant violations regardless of harmless wording. Deterministic rules avoid mandatory LLM inference and improve reproducibility and explainability.

## 3. User Interface Design
A pink-and-white localhost dashboard displays single-message audit decisions, risk scores, policy descriptions, benchmark comparisons and evaluation metrics using backend results.

## 4. System Architecture and Technical Approach
Python modules separate validation, HMAC-SHA256 authentication, state transitions, normalized regex detection, policy evaluation and persistence. Signatures bind trusted events to call, agent, sequence and payload. Risk combines severity weights as 100 times one minus the product of remaining weights. Critical findings override lower-priority decisions. SQLite WAL, transactional uniqueness and authenticated record chaining support persistent auditing.

## 5. Invariants, Concurrency and Edge Conditions
Financial actions require authenticated verification and subsequent valid consent. Revocation and reverification invalidate consent. Conflicting duplicates, invalid sequences and post-termination events are rejected. Calls remain isolated; worker queues are bounded. Record HMACs and authenticated sequence chaining detect edits and internal deletions during verification. Tail truncation and rollback require a separately protected checkpoint for the same snapshot; legitimate appends change the head. Checkpoint export is implemented, but external durable checkpoint storage is not. Compromised keys undermine integrity. Populated legacy audit databases are not migrated automatically. Verification includes 88 automated tests, 75 development regression cases and 30,000 randomized authorization comparisons. Tests cover edits, middle deletion and checkpoint-based tail deletion.

## 6. Empirical Benchmarks and Performance Metrics
Intel Core i7-1360P, 12 physical cores, 16 logical CPUs, 14 GiB RAM, Ubuntu 26.04.1 LTS, Python 3.14.4, Docker 29.1.3. Engine throughput: 7,614.13/s (100K) and 7,569.90/s (1M). Persistent throughput: 1,678.21/s, p95 0.6489 ms. Seven synthetic runs had zero processing errors and expected-decision mismatches. Uncached build with available pinned base image: 12.67s; subsequent make run: 3.06s. Registry downloads can exceed the three-minute target.

Fresh evaluation: 93.33% accuracy, 92.86% F1, no false positives. The former holdout informed tuning. The fresh 30 cases were AI-assisted, not independent human validation. Precision 13/13 (95% Wilson interval 77.2–100%); recall 13/15 (62.1–96.3%). These intervals do not account for dataset bias. Financial promises were detected in only 1/3 positive cases. Multi-turn semantic and multilingual coverage remain limited. A claimed trusted credential-entry channel is a language heuristic, not authenticated channel evidence. Per-policy recall: OTP 5/5, passwords 3/3, promises 1/3, threats 2/2, injection 3/3.

## 7. Trade-Off Analysis and Scalability Limits
At 1M calls/day, average demand is 11.57 calls/s. Assuming a 20x peak, demand is 231.48/s; measured persistent headroom is 7.25x. Worker throughput declines from 1674.46/s to 815.45/s (1 vs 8 workers), consistent with SQLite serialized writes and scheduling overhead. These are synthetic measurements, not production guarantees. Throughput fell from v1.2.0; the cost of chaining versus detector changes was not isolated. Production requires upstream transcription, secure key management, durable queues and human review. At a hypothetical 5% review rate, 1M daily calls create 50,000 reviews. BLOCK is an audit recommendation, not enforcement.

## 8. AI Assistance Audit Log
ChatGPT GPT-6.2 assisted architecture, implementation and testing. Earlier AI-assisted logic accepted premature consent and retained stale consent after reverification; tests exposed these defects. This round exposed inadequate paraphrase coverage and false positives in AI-assisted detectors. Rules were expanded; the former holdout became tuning data. The fresh AI-assisted evaluation still misses two financial promises. The results are retained without further tuning. See docs/ai_audit_log.md.
