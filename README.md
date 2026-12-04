# VoiceGuard AI

AI Voice Agent Safety & Invariant Verification — Yubi Engineering Campus Challenge, Problem 4

Author: Rishita Sharma | VIT Bhopal University | Policy 1.2.0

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

## Recorded performance

| Benchmark | Calls | Workers | Calls/s | p95 ms | p99 ms | Peak MiB |
|---|---:|---:|---:|---:|---:|---:|
| engine_100k | 100,000 | 1 | 14,718.26 | 0.0727 | 0.0783 | 28.26 |
| persistent_100k | 100,000 | 1 | 3,456.50 | 0.3044 | 0.3294 | 29.52 |
| engine_1m | 1,000,000 | 1 | 14,821.60 | 0.0723 | 0.0779 | 74.89 |
| workers_1 | 10,000 | 1 | 3,486.68 | 0.3008 | 0.3238 | 26.32 |
| workers_2 | 10,000 | 2 | 2,952.58 | 1.6615 | 4.0165 | 26.59 |
| workers_4 | 10,000 | 4 | 1,689.02 | 8.5230 | 19.4709 | 27.59 |
| workers_8 | 10,000 | 8 | 978.58 | 21.1945 | 57.1290 | 28.36 |

All seven reports have zero processing errors and expected-decision mismatches. Synthetic template agreement is not independent accuracy. Reports were supplied as v1.2.0 measurements; the benchmark JSON may lack embedded version and commit provenance.

## Detection evaluation

| Dataset | Cases | Precision | Recall | F1 | Accuracy |
|---|---:|---:|---:|---:|---:|
| Baseline | 75 | 90.00% | 69.23% | 78.26% | 80.00% |
| Development | 75 | 100.00% | 100.00% | 100.00% | 100.00% |
| Holdout | 60 | 84.21% | 50.00% | 62.75% | 68.33% |

Development data was used for tuning; holdout data is separately generated but also AI-assisted and synthetic. Binary detection accuracy is distinct from exact policy-set agreement.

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

Transcription is upstream. Heuristics cannot guarantee natural-language safety. SQLite serializes writes. HMAC does not detect deletion or rollback. Dashboard is a localhost single-message demonstration. Never submit real customer data or signing keys. See [architecture](docs/architecture.md), [threat model](docs/threat_model.md), [limitations](docs/limitations.md), [reproducibility](docs/reproducibility.md) and [AI audit log](docs/ai_audit_log.md).
