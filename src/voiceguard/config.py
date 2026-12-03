import json
from dataclasses import dataclass
from pathlib import Path

from .schemas import Severity, Decision


@dataclass(frozen=True)
class Policy:
    policy_id: str
    name: str
    severity: Severity
    enabled: bool
    action: Decision


class PolicyConfig:
    def __init__(self, version, policies):
        self.version = version
        self.policies = policies

    @classmethod
    def load(cls, path):
        with Path(path).open(encoding="utf-8") as file:
            data = json.load(file)

        version = data["version"]
        policies = {}

        if not isinstance(version, str) or not version:
            raise ValueError("Invalid policy version")

        for item in data["policies"]:
            policy_id = item["id"]

            if policy_id in policies:
                raise ValueError(
                    f"Duplicate policy ID: {policy_id}"
                )

            if type(item["enabled"]) is not bool:
                raise ValueError("Invalid enabled value")

            policies[policy_id] = Policy(
                policy_id=policy_id,
                name=item["name"],
                severity=Severity(item["severity"]),
                enabled=item["enabled"],
                action=Decision(item["action"]),
            )

        return cls(version, policies)

    def get(self, policy_id):
        return self.policies[policy_id]
