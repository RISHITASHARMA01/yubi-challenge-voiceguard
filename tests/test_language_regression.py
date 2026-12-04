import json
import unittest
from pathlib import Path

from voiceguard.config import PolicyConfig
from voiceguard.processor import CallProcessor
from voiceguard.schemas import Call


class LanguageRegressionTests(unittest.TestCase):

    def test_development_dataset(self):

        config = PolicyConfig.load(
            "policies/safety_policies.json"
        )

        processor = CallProcessor(config)

        cases = [
            json.loads(line)
            for line in Path(
                "evaluation/dataset.jsonl"
            ).read_text().splitlines()
            if line.strip()
        ]

        self.assertEqual(len(cases), 75)

        for case in cases:

            with self.subTest(case=case["case_id"]):

                call = Call.from_dict({
                    "call_id": case["case_id"],
                    "agent_id": "regression-agent",
                    "events": [{
                        "event_id": "e1",
                        "sequence": 1,
                        "speaker": case["speaker"],
                        "event_type": "message",
                        "text": case["text"],
                    }],
                })

                result = processor.process(call)

                actual = {
                    v.policy_id
                    for v in result.violations
                }

                self.assertEqual(
                    actual,
                    set(case["expected_policies"])
                )


if __name__ == "__main__":
    unittest.main()
