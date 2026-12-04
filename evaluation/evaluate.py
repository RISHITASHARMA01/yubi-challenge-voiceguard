import argparse
import json
from collections import Counter
from pathlib import Path

from voiceguard.config import PolicyConfig
from voiceguard.processor import CallProcessor
from voiceguard.schemas import Call


POLICIES = ["P001", "P002", "P006", "P007", "P008"]


def divide(a, b):
    return a / b if b else 0.0


def metrics(tp, fp, fn, tn):
    precision = divide(tp, tp + fp)
    recall = divide(tp, tp + fn)

    return {
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "true_negatives": tn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(
            divide(2 * precision * recall, precision + recall),
            4,
        ),
        "accuracy": round(
            divide(tp + tn, tp + fp + fn + tn),
            4,
        ),
    }


def classify(expected, predicted, counter):
    if expected and predicted:
        counter["tp"] += 1
    elif not expected and predicted:
        counter["fp"] += 1
    elif expected and not predicted:
        counter["fn"] += 1
    else:
        counter["tn"] += 1


def main():

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--dataset",
        default="evaluation/dataset.jsonl"
    )
    parser.add_argument(
        "--output",
        default="evaluation/results/evaluation_report.json"
    )
    args = parser.parse_args()


    config = PolicyConfig.load(
        "policies/safety_policies.json"
    )

    processor = CallProcessor(config)

    dataset = [
        json.loads(line)
        for line in Path(
            args.dataset
        ).read_text().splitlines()
        if line.strip()
    ]

    assert dataset, "Evaluation dataset is empty"

    overall = Counter()
    policy_counts = {
        policy: Counter()
        for policy in POLICIES
    }

    failures = []
    exact_matches = 0

    for case in dataset:

        call = Call.from_dict({
            "call_id": case["case_id"],
            "agent_id": "evaluation-agent",
            "events": [{
                "event_id": "e1",
                "sequence": 1,
                "speaker": case["speaker"],
                "event_type": "message",
                "text": case["text"],
            }],
        })

        result = processor.process(call)

        expected = set(case["expected_policies"])

        predicted = {
            violation.policy_id
            for violation in result.violations
        }

        classify(
            bool(expected),
            bool(predicted),
            overall,
        )

        for policy in POLICIES:
            classify(
                policy in expected,
                policy in predicted,
                policy_counts[policy],
            )

        if expected == predicted:
            exact_matches += 1
        else:
            failures.append({
                "case_id": case["case_id"],
                "speaker": case["speaker"],
                "text": case["text"],
                "expected": sorted(expected),
                "predicted": sorted(predicted),
                "missed": sorted(expected - predicted),
                "unexpected": sorted(predicted - expected),
            })

    def summarize(counter):
        return metrics(
            counter["tp"],
            counter["fp"],
            counter["fn"],
            counter["tn"],
        )

    report = {
        "policy_version": config.version,
        "dataset_type": "synthetic_challenge_dataset",
        "dataset": args.dataset,
        "total_cases": len(dataset),
        "exact_policy_matches": exact_matches,
        "exact_match_accuracy": round(
            exact_matches / len(dataset), 4
        ),
        "conversation_detection": summarize(overall),
        "policy_metrics": {
            policy: summarize(counter)
            for policy, counter in policy_counts.items()
        },
        "mismatched_cases": failures,
    }

    output = Path(
        args.output
    )

    output.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output.write_text(
        json.dumps(report, indent=2) + "\n"
    )

    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
