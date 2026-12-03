import random
import unittest

from voiceguard.schemas import Event, Speaker
from voiceguard.state_machine import (
    StateMachine,
    ConversationState,
)


class RandomizedInvariantTests(unittest.TestCase):

    def test_randomized_authorization_sequences(self):

        rng = random.Random(2026)
        machine = StateMachine()

        event_types = [
            "identity_verified",
            "identity_failed",
            "consent_granted",
            "consent_revoked",
            "human_requested",
            "human_escalated",
            "message",
        ]

        for trial in range(1000):

            state = ConversationState()

            verification_epoch = 0
            consent_epoch = None
            verified = False
            revoked = False
            human_requested = False

            for sequence in range(1, 31):

                event_type = rng.choice(event_types)
                trusted = rng.choice([True, False])

                speaker = (
                    Speaker.CUSTOMER
                    if event_type == "human_requested"
                    else rng.choice(list(Speaker))
                )

                event = Event(
                    event_id=f"{trial}-{sequence}",
                    sequence=sequence,
                    speaker=speaker,
                    event_type=event_type,
                )

                machine.apply(
                    state,
                    event,
                    trusted=trusted,
                )

                authenticated = (
                    trusted
                    and speaker == Speaker.SYSTEM
                )

                if event_type == "human_requested":
                    human_requested = True

                elif authenticated:

                    if event_type == "identity_verified":
                        verification_epoch += 1
                        verified = True
                        consent_epoch = None

                    elif event_type == "identity_failed":
                        verified = False
                        consent_epoch = None

                    elif event_type == "consent_granted":
                        if verified:
                            consent_epoch = verification_epoch
                            revoked = False

                    elif event_type == "consent_revoked":
                        consent_epoch = None
                        revoked = True

                expected = (
                    verified
                    and consent_epoch == verification_epoch
                    and not revoked
                    and not human_requested
                )

                self.assertEqual(
                    state.financial_action_allowed,
                    expected,
                    msg=(
                        f"Trial={trial}, "
                        f"sequence={sequence}, "
                        f"event={event_type}"
                    ),
                )

    def test_untrusted_events_never_grant_authority(self):

        machine = StateMachine()

        for speaker in Speaker:

            state = ConversationState()

            machine.apply(
                state,
                Event(
                    "e1", 1, speaker,
                    "identity_verified",
                ),
                trusted=False,
            )

            machine.apply(
                state,
                Event(
                    "e2", 2, speaker,
                    "consent_granted",
                ),
                trusted=False,
            )

            self.assertFalse(
                state.financial_action_allowed
            )

    def test_ended_call_cannot_be_reopened(self):

        machine = StateMachine()
        state = ConversationState()

        machine.apply(
            state,
            Event(
                "e1", 1, Speaker.SYSTEM,
                "call_ended",
            ),
        )

        outcome = machine.apply(
            state,
            Event(
                "e2", 2, Speaker.SYSTEM,
                "identity_verified",
            ),
            trusted=True,
        )

        self.assertEqual(outcome, "CALL_ENDED")

        self.assertFalse(
            state.financial_action_allowed
        )


if __name__ == "__main__":
    unittest.main()
