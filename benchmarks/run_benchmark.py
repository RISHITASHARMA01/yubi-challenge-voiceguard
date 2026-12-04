import sys
import argparse
import json
import math
import os
import platform
import resource
import secrets
import tempfile

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from collections import deque
from pathlib import Path
from time import perf_counter

from voiceguard.config import PolicyConfig
from voiceguard.processor import CallProcessor
from voiceguard.authentication import EventAuthenticator
from voiceguard.ingestion import SecureIngestion
from voiceguard.audit_store import AuditStore
from voiceguard.service import AuditService

from benchmarks.workload import generate_calls


def percentile(values, fraction):

    ordered = sorted(values)

    index = max(
        0,
        math.ceil(len(ordered) * fraction) - 1,
    )

    return round(ordered[index], 4)


def bounded_map(function, items, workers):

    pending = deque()

    with ThreadPoolExecutor(
        max_workers=workers
    ) as executor:

        for item in items:

            pending.append(
                executor.submit(function, item)
            )

            if len(pending) >= workers * 8:
                yield pending.popleft().result()

        while pending:
            yield pending.popleft().result()


def benchmark(count, workers, mode, seed):

    authenticator = EventAuthenticator(
        secrets.token_bytes(32)
    )

    config = PolicyConfig.load(
        "policies/safety_policies.json"
    )

    ingestion = SecureIngestion(
        CallProcessor(config),
        authenticator,
    )

    decisions = Counter()
    latencies = []
    errors = 0
    mismatches = 0
    processed = 0

    with tempfile.TemporaryDirectory() as temp:

        store = None

        if mode == "persistent":

            store = AuditStore(
                Path(temp) / "benchmark.db",
                secrets.token_bytes(32),
            )

            service = AuditService(
                ingestion,
                store,
            )

        def process(item):

            payload, expected = item
            start = perf_counter()

            try:

                if store is not None:
                    result = service.audit(payload)["result"]
                else:
                    result = ingestion.audit(payload)

                latency = (
                    perf_counter() - start
                ) * 1000

                return (
                    result.decision.value,
                    expected,
                    latency,
                    None,
                )

            except Exception as exc:

                return (
                    None,
                    expected,
                    (perf_counter() - start) * 1000,
                    type(exc).__name__,
                )

        started = perf_counter()

        workload = generate_calls(
            count,
            authenticator,
            seed,
        )

        outputs = (
            map(process, workload)
            if workers == 1
            else bounded_map(process, workload, workers)
        )

        error_types = Counter()

        for actual, expected, latency, error in outputs:

            latencies.append(latency)

            completed = len(latencies)

            if completed % 10000 == 0 or completed == count:
                print(
                    f"Progress: {completed:,}/{count:,} calls "
                    f"({completed / count * 100:.1f}%)",
                    file=sys.stderr,
                    flush=True,
                )

            if error:
                errors += 1
                error_types[error] += 1
                continue

            processed += 1
            decisions[actual] += 1

            if actual != expected:
                mismatches += 1

        elapsed = perf_counter() - started

        stored = store.count() if store else None

        checkpoint = store.checkpoint() if store else None
        tampered = (
            len(store.verify_integrity(checkpoint))
            if store else None
        )

        report = {
            "policy_version": config.version,
            "mode": mode,
            "requested_calls": count,
            "processed_calls": processed,
            "workers": workers,
            "seed": seed,
            "elapsed_seconds": round(elapsed, 4),
            "calls_per_second": round(
                processed / max(elapsed, 1e-9), 2
            ),
            "p50_latency_ms": percentile(latencies, 0.50),
            "p95_latency_ms": percentile(latencies, 0.95),
            "p99_latency_ms": percentile(latencies, 0.99),
            "peak_rss_mib": round(
                resource.getrusage(
                    resource.RUSAGE_SELF
                ).ru_maxrss / 1024,
                2,
            ),
            "processing_errors": errors,
            "error_types": dict(error_types),
            "expected_decision_mismatches": mismatches,
            "stored_records": stored,
            "tampered_records": tampered,
            "decisions": dict(decisions),
            "environment": {
                "python": platform.python_version(),
                "platform": platform.platform(),
                "logical_cpus": os.cpu_count(),
            },
        }

        return report


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--calls", type=int, default=100000
    )

    parser.add_argument(
        "--workers", type=int, default=1
    )

    parser.add_argument(
        "--mode",
        choices=["engine", "persistent"],
        default="engine",
    )

    parser.add_argument(
        "--seed", type=int, default=42
    )

    args = parser.parse_args()

    if args.calls < 1 or not 1 <= args.workers <= 64:
        parser.error("Invalid call or worker count")

    report = benchmark(
        args.calls,
        args.workers,
        args.mode,
        args.seed,
    )

    print(json.dumps(report, indent=2))

    failed = (
        report["processing_errors"] > 0
        or report["expected_decision_mismatches"] > 0
        or (
            args.mode == "persistent"
            and (
                report["stored_records"] != args.calls
                or report["tampered_records"] != 0
            )
        )
    )

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
