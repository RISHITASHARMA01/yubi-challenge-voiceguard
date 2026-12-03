import argparse
import json
import sys

from collections import Counter
from dataclasses import asdict
from pathlib import Path
from time import perf_counter

from .schemas import Call, ValidationError
from .config import PolicyConfig
from .processor import CallProcessor


def audit_file(input_path, policy_path):

    config = PolicyConfig.load(policy_path)
    processor = CallProcessor(config)

    counts = Counter()
    total = 0
    errors = 0

    started = perf_counter()

    with Path(input_path).open(
        encoding="utf-8"
    ) as source:

        for line_number, line in enumerate(source, 1):

            if not line.strip():
                continue

            total += 1

            try:
                call = Call.from_dict(
                    json.loads(line)
                )

                result = processor.process(call)

                counts[result.decision.value] += 1

                print(json.dumps(asdict(result)))

            except (
                json.JSONDecodeError,
                ValidationError,
            ):
                errors += 1

                print(json.dumps({
                    "line": line_number,
                    "status": "INVALID_INPUT"
                }))

    elapsed = perf_counter() - started

    summary = {
        "total_calls": total,
        "processed_calls": total - errors,
        "invalid_calls": errors,
        "decisions": dict(counts),
        "elapsed_seconds": round(elapsed, 6),
        "calls_per_second": round(
            total / max(elapsed, 1e-9), 2
        ),
    }

    print(
        json.dumps({"summary": summary}),
        file=sys.stderr
    )

    return 1 if errors else 0


def main():

    parser = argparse.ArgumentParser(
        description="VoiceGuard AI safety auditor"
    )

    parser.add_argument(
        "--input",
        default="data/sample_calls.jsonl"
    )

    parser.add_argument(
        "--policies",
        default="policies/safety_policies.json"
    )

    args = parser.parse_args()

    return audit_file(
        args.input,
        args.policies
    )


if __name__ == "__main__":
    raise SystemExit(main())
