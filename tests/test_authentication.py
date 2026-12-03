import unittest

from dataclasses import replace

from voiceguard.schemas import Call, Decision
from voiceguard.config import PolicyConfig
from voiceguard.processor import CallProcessor
from voiceguard.authentication import EventAuthenticator
from voiceguard.ingestion import SecureIngestion


class AuthenticationTests(unittest.TestCase):

    def setUp(self):
        self.auth = EventAuthenticator(b"x" * 32)

        self.payload = {
            "call_id": "call-1",
            "agent_id": "agent-1",
            "events": [
                {
                    "event_id": "e1",
                    "sequence": 1,
                    "speaker": "system",
                    "event_type": "identity_verified",
                },
                {
                    "event_id": "e2",
                    "sequence": 2,
                    "speaker": "system",
                    "event_type": "consent_granted",
                },
                {
                    "event_id": "e3",
                    "sequence": 3,
                    "speaker": "agent",
                    "event_type": "financial_action",
                },
            ],
        }

        self.call = Call.from_dict(self.payload)

        config = PolicyConfig.load(
            "policies/safety_policies.json"
        )

        self.ingestion = SecureIngestion(
            CallProcessor(config),
            self.auth,
        )

    def test_valid_signature(self):
        event = self.call.events[0]
        signature = self.auth.sign(self.call, event)

        self.assertTrue(
            self.auth.verify(
                self.call, event, signature
            )
        )

    def test_wrong_key(self):
        event = self.call.events[0]

        signature = EventAuthenticator(
            b"y" * 32
        ).sign(self.call, event)

        self.assertFalse(
            self.auth.verify(
                self.call, event, signature
            )
        )

    def test_modified_event(self):
        event = self.call.events[0]
        signature = self.auth.sign(self.call, event)

        modified = replace(
            event,
            event_type="consent_granted"
        )

        self.assertFalse(
            self.auth.verify(
                self.call, modified, signature
            )
        )

    def test_cross_call_replay(self):
        event = self.call.events[0]
        signature = self.auth.sign(self.call, event)

        other_call = replace(
            self.call,
            call_id="call-2"
        )

        self.assertFalse(
            self.auth.verify(
                other_call, event, signature
            )
        )

    def test_cross_agent_replay(self):
        event = self.call.events[0]
        signature = self.auth.sign(self.call, event)

        other_call = replace(
            self.call,
            agent_id="agent-2"
        )

        self.assertFalse(
            self.auth.verify(
                other_call, event, signature
            )
        )

    def test_sequence_tampering(self):
        event = self.call.events[0]
        signature = self.auth.sign(self.call, event)

        modified = replace(event, sequence=2)

        self.assertFalse(
            self.auth.verify(
                self.call, modified, signature
            )
        )

    def test_unsigned_events_rejected(self):
        result = self.ingestion.audit(self.payload)

        self.assertEqual(
            result.decision, Decision.BLOCK
        )

    def test_signed_events_accepted(self):
        self.payload["signatures"] = {
            event.event_id: self.auth.sign(
                self.call, event
            )
            for event in self.call.events[:2]
        }

        result = self.ingestion.audit(self.payload)

        self.assertEqual(
            result.decision, Decision.PASS
        )

    def test_malformed_signature(self):
        event = self.call.events[0]

        self.assertFalse(
            self.auth.verify(
                self.call, event, "invalid"
            )
        )

    def test_short_key_rejected(self):
        with self.assertRaises(ValueError):
            EventAuthenticator(b"short")

    def test_untrusted_ids_in_payload_ignored(self):
        self.payload["trusted_event_ids"] = [
            "e1", "e2"
        ]

        result = self.ingestion.audit(self.payload)

        self.assertEqual(
            result.decision, Decision.BLOCK
        )


if __name__ == "__main__":
    unittest.main()
