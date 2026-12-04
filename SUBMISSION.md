# Problem 4 — AI Voice Agent Safety & Invariant Verification

Candidate: Rishita Sharma
Institution: VIT Bhopal University
Roll number: 23BCY10121
Repository: https://github.com/RISHITASHARMA01/yubi-challenge-voiceguard
Target implementation commit: aeb25354072c951a17766278bbeff95ab4e6f373

## 1. Problem Definition
Autonomous financial voice agents can solicit credentials, misrepresent products or initiate unauthorized actions. VoiceGuard audits transcripts and structured events against configurable policies and authorization invariants, targeting 100,000 daily calls.

## 2. Solution Approach
Validated calls pass through authenticated event ingestion, state tracking and language detection. An OTP request triggers a critical finding; an unauthorized financial action triggers invariant violations regardless of harmless wording. Deterministic rules avoid mandatory LLM inference and improve reproducibility and explainability.

## 3. User Interface Design
A pink-and-white localhost dashboard displays single-message audit decisions, risk scores, policy descriptions, benchmark comparisons and evaluation metrics using backend results.

## 4. System Architecture and Technical Approach
Python modules separate validation, HMAC-SHA256 authentication, state transitions, normalized regex detection, policy evaluation and persistence. Signatures bind trusted events to call, agent, sequence and payload. Risk combines severity weights as 100 times one minus the product of remaining weights. Critical findings override lower-priority decisions. SQLite WAL, transactional uniqueness and record HMACs support persistent auditing.

## 5. Invariants, Concurrency and Edge Conditions
Financial actions require verified identity and valid consent. Untrusted events cannot grant authorization. Revocation and re-verification invalidate consent. Conflicting duplicates, invalid sequences and post-termination events are rejected. Call states remain isolated. Bounded worker queues limit pending work. Verification includes 85 automated test methods, 75 development regression examples and 30,000 randomized authorization-state comparisons.

## 6. Empirical Benchmarks and Performance Metrics
Synthetic 100,000-call engine throughput was 14,718.26 calls/s. Persistent throughput was 3,456.50 calls/s, p95 0.3044 ms. The million-call engine stress test achieved 14,821.60 calls/s. Seven reports recorded zero processing errors and expected-decision mismatches. Development binary accuracy improved from 80.00% to 100.00%; separate synthetic holdout accuracy was 68.33%, F1 62.75%. Cached Docker execution took 2.058 seconds. Reports contain environment and detailed measurements.

## 7. Trade-Off Analysis and Scalability Limits
Heuristics cannot guarantee arbitrary language safety. Synthetic evaluation is not production validation. SQLite write serialization limits scaling; at 10x volume evaluate durable queues, partitioning and a production database. Transcription and identity providers are upstream. BLOCK is an audit recommendation. Docker registry delays can exceed three minutes; local execution avoids downloads.

## 8. AI Assistance Audit Log
ChatGPT GPT-6.2 assisted architecture, code, debugging, tests and documentation. Initial AI-assisted state logic accepted consent before verification and retained consent after re-verification. Regression tests exposed both defects; fresh consent is now required after verification. Randomized comparisons validate modeled behavior. Additional corrections and limitations appear in docs/ai_audit_log.md. The candidate must review and defend the implementation.
