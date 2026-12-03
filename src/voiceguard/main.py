import argparse
import json
import os
import secrets
import sys

from collections import Counter
from dataclasses import asdict
from pathlib import Path
from time import perf_counter

from .config import PolicyConfig
from .processor import CallProcessor
from .authentication import EventAuthenticator
from .ingestion import SecureIngestion
from .audit_store import AuditStore
from .service import AuditService
from .batch_processor import BatchProcessor


def load_key(name, required=False):
    value = os.environ.get(name)

    if value is None:
        if required:
            raise ValueError(
                f"Missing environment variable: {name}"
            )
        return secrets.token_bytes(32)

    key = bytes.fromhex(value)

    if len(key) < 32:
        raise ValueError(f"Invalid key: {name}")

    return key


def read_calls(path):

    with Path(path).open(encoding="utf-8") as source:

        for line in source:

            if not line.strip():
                continue

            try:
                yield json.loads(line)

            except json.JSONDecodeError:
                yield None


def main():

    parser = argparse.ArgumentParser(
        description="VoiceGuard AI safety auditor"
    )

    parser.add_argument(
        "--input",
        default="data/sample_calls.jsonl",
    )

    parser.add_argument(
        "--policies",
        default="policies/safety_policies.json",
    )

    parser.add_argument(
        "--db",
        default=None,
    )

    parser.add_argument(
        "--workers",
        type=int,
        default=1,
    )

    args = parser.parse_args()

    config = PolicyConfig.load(args.policies)

    authenticator = EventAuthenticator(
        load_key("VOICEGUARD_EVENT_KEY")
    )

    ingestion = SecureIngestion(
        CallProcessor(config),
        authenticator,
    )

    counts = Counter()
    total = 0
    errors = 0
    duplicates = 0

    started = perf_counter()

    if args.db:

        store = AuditStore(
            args.db,
            load_key(
                "VOICEGUARD_AUDIT_KEY",
                required=True,
            ),
        )

        service = AuditService(
            ingestion,
            store,
        )

        batch = BatchProcessor(
            service,
            workers=args.workers,
            max_pending=max(32, args.workers),
        )

        outputs = batch.process(
            read_calls(args.input)
        )

    else:

        from .schemas import ValidationError

        def direct():
            for payload in read_calls(args.input):

                try:
                    yield {
                        "status": "SUCCESS",
                        "result": ingestion.audit(payload),
                    }

                except ValidationError:
                    yield {
                        "status": "INVALID_INPUT",
                    }

        outputs = direct()

    for output in outputs:

        total += 1

        if output["status"] != "SUCCESS":

            errors += 1
            print(json.dumps(output))
            continue

        result = output["result"]

        counts[result.decision.value] += 1

        if output.get("storage_status") == "DUPLICATE":
            duplicates += 1

        print(json.dumps(asdict(result)))

    elapsed = perf_counter() - started

    summary = {
        "total_calls": total,
        "processed_calls": total - errors,
        "invalid_calls": errors,
        "duplicate_calls": duplicates,
        "decisions": dict(counts),
        "elapsed_seconds": round(elapsed, 6),
        "calls_per_second": round(
            total / max(elapsed, 1e-9), 2
        ),
    }

    print(
        json.dumps({"summary": summary}),
        file=sys.stderr,
    )

    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
