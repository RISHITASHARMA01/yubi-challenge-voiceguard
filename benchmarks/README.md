# Benchmarks

| Benchmark | Calls | Workers | Calls/s | p95 ms | p99 ms | Peak MiB |
|---|---:|---:|---:|---:|---:|---:|
| engine_100k | 100,000 | 1 | 14,718.26 | 0.0727 | 0.0783 | 28.26 |
| persistent_100k | 100,000 | 1 | 3,456.50 | 0.3044 | 0.3294 | 29.52 |
| engine_1m | 1,000,000 | 1 | 14,821.60 | 0.0723 | 0.0779 | 74.89 |
| workers_1 | 10,000 | 1 | 3,486.68 | 0.3008 | 0.3238 | 26.32 |
| workers_2 | 10,000 | 2 | 2,952.58 | 1.6615 | 4.0165 | 26.59 |
| workers_4 | 10,000 | 4 | 1,689.02 | 8.5230 | 19.4709 | 27.59 |
| workers_8 | 10,000 | 8 | 978.58 | 21.1945 | 57.1290 | 28.36 |

Seeded synthetic workload. Engine mode measures in-memory auditing; persistent mode includes SQLite. Throughput includes generation and processing; service latency excludes queue wait. Peak RSS measures benchmark process memory. Integrity checks follow persistent processing. Template agreement is not independent accuracy.

100,000 calls/day averages 1.16 calls/s. Measured capacity is workload-specific, not a production guarantee. SQLite serializes writes and additional threads can introduce contention.

Environment: `{"python": "3.14.4", "platform": "Linux-7.0.0-38-generic-x86_64-with-glibc2.43", "logical_cpus": 16}`.
