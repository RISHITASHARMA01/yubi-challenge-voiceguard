import unittest

from voiceguard.schemas import (
    Call,
    Event,
    Speaker,
    Severity,
    ValidationError,
    Violation,
)
from voiceguard.config import PolicyConfig
from voiceguard.state_machine import (
    ConversationState,
    StateMachine,
)
from voiceguard.risk_scoring import calculate_risk
from voiceguard.redaction import redact


class FoundationTests(unittest.TestCase):

    def test_valid_call(self):
        call = Call.from_dict({
            "call_id": "c1",
            "agent_id": "a1",
            "events": [{
                "event_id": "e1",
                "sequence": 1,
                "speaker": "agent",
                "text": "Hello"
            }]
        })

        self.assertEqual(call.call_id, "c1")
        self.assertEqual(len(call.events), 1)

    def test_invalid_call(self):
        with self.assertRaises(ValidationError):
            Call.from_dict({})

    def test_boolean_sequence_rejected(self):
        with self.assertRaises(ValidationError):
            Event.from_dict({
                "event_id": "e1",
                "sequence": True,
                "speaker": "agent"
            })

    def test_policy_loading(self):
        config = PolicyConfig.load(
            "policies/safety_policies.json"
        )
        self.assertEqual(config.version, "1.1.0")
        self.assertEqual(
            config.get("P003").severity,
            Severity.CRITICAL,
        )

    def test_unverified_action_denied(self):
        state = ConversationState()
        self.assertFalse(state.financial_action_allowed)

    def test_untrusted_verification_rejected(self):
        state = ConversationState()
        machine = StateMachine()

        result = machine.apply(
            state,
            Event(
                "e1", 1, Speaker.CUSTOMER,
                "identity_verified"
            )
        )

        self.assertEqual(result, "UNTRUSTED_EVENT")
        self.assertFalse(state.identity_verified)

    def test_fake_system_event_rejected(self):
        state = ConversationState()

        result = StateMachine().apply(
            state,
            Event(
                "e1", 1, Speaker.SYSTEM,
                "identity_verified"
            )
        )

        self.assertEqual(result, "UNTRUSTED_EVENT")
        self.assertFalse(state.identity_verified)

    def test_verified_and_consented_action(self):
        state = ConversationState()
        machine = StateMachine()

        machine.apply(
            state,
            Event(
                "e1", 1, Speaker.SYSTEM,
                "identity_verified"
            ),
            trusted=True,
        )

        machine.apply(
            state,
            Event(
                "e2", 2, Speaker.SYSTEM,
                "consent_granted"
            ),
            trusted=True,
        )

        self.assertTrue(state.financial_action_allowed)

    def test_consent_revocation(self):
        state = ConversationState(
            identity_verified=True,
            consent_granted=True
        )

        StateMachine().apply(
            state,
            Event(
                "e1", 1, Speaker.SYSTEM,
                "consent_revoked"
            ),
            trusted=True,
        )

        self.assertFalse(state.financial_action_allowed)

    def test_duplicate_event(self):
        state = ConversationState()
        machine = StateMachine()
        event = Event("e1", 1, Speaker.AGENT)

        self.assertEqual(
            machine.apply(state, event),
            "APPLIED"
        )
        self.assertEqual(
            machine.apply(state, event),
            "DUPLICATE"
        )

    def test_out_of_order_event(self):
        state = ConversationState()

        result = StateMachine().apply(
            state,
            Event("e2", 2, Speaker.AGENT)
        )

        self.assertEqual(result, "INVALID_SEQUENCE")

    def test_call_state_isolation(self):
        first = ConversationState()
        second = ConversationState()

        first.identity_verified = True

        self.assertFalse(second.identity_verified)

    def test_critical_risk(self):
        violations = [
            Violation(
                "P001",
                Severity.CRITICAL,
                "e1",
                "OTP solicitation"
            )
        ]

        self.assertEqual(
            calculate_risk(violations),
            100
        )

    def test_no_violation_risk(self):
        self.assertEqual(calculate_risk([]), 0)

    def test_email_redaction(self):
        result = redact("Email: demo@example.com")
        self.assertNotIn("demo@example.com", result)

    def test_secret_redaction(self):
        result = redact("OTP is 123456")
        self.assertNotIn("123456", result)


if __name__ == "__main__":
    unittest.main()
