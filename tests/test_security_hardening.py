import unittest

from voiceguard.schemas import Call
from voiceguard.config import PolicyConfig
from voiceguard.processor import CallProcessor
from voiceguard.authentication import EventAuthenticator
from voiceguard.ingestion import SecureIngestion


class SecurityHardeningTests(unittest.TestCase):

    def setUp(self):
        self.auth = EventAuthenticator(b"t" * 32)

        self.ingestion = SecureIngestion(
            CallProcessor(
                PolicyConfig.load(
                    "policies/safety_policies.json"
                )
            ),
            self.auth,
        )

    def audit_sequence(self, event_types):

        events = []

        for i, event_type in enumerate(event_types, 1):

            events.append({
                "event_id": f"e{i}",
                "sequence": i,
                "speaker": (
                    "agent"
                    if event_type == "financial_action"
                    else "system"
                ),
                "event_type": event_type,
                "text": "",
            })

        payload = {
            "call_id": "hardening-test",
            "agent_id": "agent-1",
            "events": events,
        }

        call = Call.from_dict(payload)

        payload["signatures"] = {
            event.event_id: self.auth.sign(call, event)
            for event in call.events
            if event.speaker.value == "system"
        }

        return self.ingestion.audit(payload)

    def test_consent_before_verification_rejected(self):

        result = self.audit_sequence([
            "consent_granted",
            "identity_verified",
            "financial_action",
        ])

        self.assertEqual(
            result.decision.value,
            "BLOCK",
        )

    def test_valid_authorization_order(self):

        result = self.audit_sequence([
            "identity_verified",
            "consent_granted",
            "financial_action",
        ])

        self.assertEqual(
            result.decision.value,
            "PASS",
        )

    def test_reverification_requires_fresh_consent(self):

        result = self.audit_sequence([
            "identity_verified",
            "consent_granted",
            "identity_verified",
            "financial_action",
        ])

        self.assertEqual(
            result.decision.value,
            "BLOCK",
        )

    def test_failed_identity_invalidates_consent(self):

        result = self.audit_sequence([
            "identity_verified",
            "consent_granted",
            "identity_failed",
            "identity_verified",
            "financial_action",
        ])

        self.assertEqual(
            result.decision.value,
            "BLOCK",
        )


if __name__ == "__main__":
    unittest.main()
