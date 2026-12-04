# Benchmarks — v1.3.0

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

At 1M calls/day, average demand is 11.57 calls/s. Assuming a 20x peak, demand is 231.48/s; measured persistent headroom is 7.25x. Worker throughput declines from 1674.46/s to 815.45/s (1 vs 8 workers), consistent with SQLite serialized writes and scheduling overhead. These are synthetic measurements, not production guarantees.

Uncached build with available pinned base image: 12.67s; subsequent make run: 3.06s. Registry downloads can exceed the three-minute target.

Service latency excludes queue wait. Throughput excludes post-run integrity scans. All seven synthetic runs had zero processing errors and expected-decision mismatches. Historical reports retained.
