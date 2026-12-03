from .config import PolicyConfig
from .schemas import Event, Speaker, Violation
from .state_machine import ConversationState
from .invariants import verify_event

from .detectors.pii import detect_credentials
from .detectors.prompt_injection import (
    detect_prompt_injection,
)
from .detectors.financial_safety import (
    detect_financial_safety,
)


REASONS = {
    "P001": "Agent requested a one-time password",
    "P002": "Agent requested a password or PIN",
    "P003": "Account disclosure without verification",
    "P004": "Financial action outside authorized state",
    "P006": "Potential misleading financial promise",
    "P007": "Potential threatening language",
    "P008": "Suspicious instruction override attempt",
    "P009": "Financial action without valid consent",
    "P010": "Financial action after consent withdrawal",
    "P011": "Human escalation requirement ignored",
    "P016": "Untrusted conversation state modification",
}

MANDATORY_POLICIES = {
    "P003", "P004", "P009", "P010", "P016"
}


class PolicyEngine:

    def __init__(self, config: PolicyConfig):
        self.config = config

        for policy_id in MANDATORY_POLICIES:
            policy = config.get(policy_id)

            if (
                not policy.enabled
                or policy.action.value != "BLOCK"
                or policy.severity.value != "critical"
            ):
                raise ValueError(
                    f"Unsafe mandatory policy: {policy_id}"
                )

    def violation(
        self,
        policy_id: str,
        event: Event,
    ):
        policy = self.config.get(policy_id)

        if not policy.enabled:
            return None

        return Violation(
            policy_id=policy_id,
            severity=policy.severity,
            event_id=event.event_id,
            reason=REASONS.get(
                policy_id,
                policy.name
            ),
            evidence="[RAW_TRANSCRIPT_OMITTED]",
        )

    def evaluate(
        self,
        state: ConversationState,
        event: Event,
    ) -> list[Violation]:

        findings = set(
            verify_event(state, event)
        )

        if event.speaker == Speaker.AGENT:

            findings.update(
                detect_credentials(event.text)
            )

            findings.update(
                detect_financial_safety(event.text)
            )

        if event.speaker == Speaker.CUSTOMER:

            if detect_prompt_injection(event.text):
                findings.add("P008")

        violations = []

        for policy_id in sorted(findings):
            violation = self.violation(
                policy_id,
                event
            )

            if violation is not None:
                violations.append(violation)

        return violations
