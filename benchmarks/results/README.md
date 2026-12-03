# Preliminary Performance Evaluation

## Environment

- Python: 3.14.4
- Operating system: Linux x86_64
- Logical CPUs: 16
- Workload seed: 42
- Workload: synthetic financial voice-agent conversations

## Results

| Benchmark | Calls | Time (s) | Calls/sec |
|---|---:|---:|---:|
| Engine | 100000 | 7.99 | 12515.71 |
| Persistent | 100000 | 48.7786 | 2050.08 |
| Engine stress | 1000000 | 82.1151 | 12178.03 |

All completed benchmarks reported zero processing errors
and zero expected-decision mismatches.

The persistent benchmark stored 100000 unique audit
records with zero detected record-integrity failures.

## Concurrency Analysis

| Workers | Calls/sec | P99 latency (ms) |
|---|---:|---:|
| 1 | 1894.34 | 1.2636 |
| 2 | 1515.61 | 9.2199 |
| 4 | 1032.87 | 35.0171 |

A single worker performed best among completed
configurations for the tested SQLite workload.

The eight-worker run was incomplete and is excluded.

## Limitations

- Synthetic workloads are not production call recordings.
- Expected outcomes are derived from scenario templates.
- Zero mismatches do not establish real-world accuracy.
- Latency excludes time spent waiting in the worker queue.
- Throughput includes workload generation and scheduling.
- Final database integrity scanning is outside timed throughput.
- Latency samples are retained in memory by the benchmark.
- Results are from individual runs on one machine.
- These measurements precede final security hardening.
