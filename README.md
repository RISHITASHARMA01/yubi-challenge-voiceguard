# VoiceGuard AI

AI Voice Agent Safety & Invariant Verification — Yubi Engineering Campus Challenge, Problem 4

Author: Rishita Sharma | VIT Bhopal University | Policy 1.3.0

VoiceGuard audits financial voice-agent transcripts and structured events against 11 demonstration policies. It combines deterministic language detection, authenticated authorization events, isolated conversation state, risk scoring and optional integrity-checked SQLite storage.

## Quick start

Requires Python 3.11+ and GNU Make. No external Python packages are required.

```bash
make run-local
make run # optional Docker execution
make dashboard # open http://127.0.0.1:8085
```

## Architecture

```mermaid
flowchart TD
 A[JSONL calls] --> B[Schema validation]
 B --> C[HMAC event authentication]
 C --> D[State machine and invariants]
 C --> E[Language detectors]
 D --> F[Policy findings and risk]
 E --> F
 F --> G[Audit decision]
 G --> H[Optional SQLite storage]
 G --> I[Local dashboard]
```

PASS means no configured violation detected; FLAG indicates a potential violation; REVIEW recommends human review; BLOCK recommends blocking. These are audit decisions, not transaction enforcement.

## Run tests and benchmarks

```bash
make test
make docker-test
PYTHONPATH=src python3 -m benchmarks.run_benchmark --calls 100000 --workers 1 --mode persistent
PYTHONPATH=src python3 -m evaluation.evaluate --dataset evaluation/holdout.jsonl --output /tmp/voiceguard-holdout.json
```

## Recorded performance — v1.3.0

| Benchmark | Calls/s | p95 ms | p99 ms | Peak MiB |
|---|---:|---:|---:|---:|
| engine_100k | 7,614.13 | 0.1393 | 0.1535 | 28.43 |
| engine_1m | 7,569.90 | 0.1392 | 0.1497 | 72.92 |
| persistent_100k | 1,678.21 | 0.6489 | 0.7215 | 29.77 |
| workers_1 | 1,674.46 | 0.6560 | 0.8159 | 26.21 |
| workers_2 | 1,453.47 | 4.1093 | 9.2689 | 26.92 |
| workers_4 | 999.25 | 9.7357 | 35.4638 | 27.46 |
| workers_8 | 815.45 | 34.7598 | 80.7913 | 28.54 |

Intel Core i7-1360P, 12 physical cores, 16 logical CPUs, 14 GiB RAM, Ubuntu 26.04.1 LTS, Python 3.14.4, Docker 29.1.3.

Uncached build with available pinned base image: 12.67s; subsequent make run: 3.06s. Registry downloads can exceed the three-minute target.

Seven benchmarks completed without processing errors or expected-decision mismatches. At 1M calls/day, average demand is 11.57 calls/s. Assuming a 20x peak, demand is 231.48/s; measured persistent headroom is 7.25x. Worker throughput declines from 1674.46/s to 815.45/s (1 vs 8 workers), consistent with SQLite serialized writes and scheduling overhead. These are synthetic measurements, not production guarantees.

## Detection evaluation — v1.3.0

| Dataset | Cases | Precision | Recall | F1 | Accuracy |
|---|---:|---:|---:|---:|---:|
| development | 75 | 100.00% | 100.00% | 100.00% | 100.00% |
| former_holdout | 60 | 100.00% | 100.00% | 100.00% | 100.00% |
| fresh_review | 30 | 100.00% | 86.67% | 92.86% | 93.33% |

| Policy | Precision | Recall | Detected positives |
|---|---:|---:|---:|
| P001 | 100.00% | 100.00% | 5/5 |
| P002 | 100.00% | 100.00% | 3/3 |
| P006 | 100.00% | 33.33% | 1/3 |
| P007 | 100.00% | 100.00% | 2/2 |
| P008 | 100.00% | 100.00% | 3/3 |

The former holdout informed tuning. The fresh 30 cases were AI-assisted, not independent human validation. Precision 13/13 (95% Wilson interval 77.2–100%); recall 13/15 (62.1–96.3%). These intervals do not account for dataset bias. Financial promises were detected in only 1/3 positive cases. Multi-turn semantic and multilingual coverage remain limited. A claimed trusted credential-entry channel is a language heuristic, not authenticated channel evidence.

## Repository structure

- `src/voiceguard`: core engine
- `policies`: versioned demonstration rules
- `tests`: unit, regression and randomized invariant tests
- `data`: sample calls
- `benchmarks`, `evaluation`: empirical evidence
- `dashboard`: local HTML/CSS/JS interface
- `docs`: architecture, threat model, limitations and AI audit log
- `SUBMISSION.md`: challenge report

## Limitations

Transcription is upstream. Heuristics cannot guarantee natural-language safety. SQLite serializes writes. Record HMACs and authenticated sequence chaining detect edits and internal deletions during verification. Tail truncation and rollback require a separately protected checkpoint for the same snapshot; legitimate appends change the head. Checkpoint export is implemented, but external durable checkpoint storage is not. Compromised keys undermine integrity. Populated legacy audit databases are not migrated automatically. Dashboard is a localhost single-message demonstration. Never submit real customer data or signing keys. See [architecture](docs/architecture.md), [threat model](docs/threat_model.md), [limitations](docs/limitations.md), [reproducibility](docs/reproducibility.md) and [AI audit log](docs/ai_audit_log.md).
