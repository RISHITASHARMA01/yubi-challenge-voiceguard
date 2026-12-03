from dataclasses import dataclass, field

from .schemas import Event, Speaker


@dataclass
class ConversationState:
    identity_verified: bool = False
    consent_granted: bool = False
    consent_revoked: bool = False
    human_requested: bool = False
    human_escalated: bool = False
    ended: bool = False
    last_sequence: int = 0
    processed_events: set[str] = field(default_factory=set)

    @property
    def financial_action_allowed(self):
        return (
            self.identity_verified
            and self.consent_granted
            and not self.consent_revoked
            and not self.ended
            and not self.human_requested
        )


class StateMachine:
    TRUSTED_EVENTS = {
        "identity_verified",
        "identity_failed",
        "consent_granted",
        "consent_revoked",
        "human_escalated",
    }

    def apply(
        self,
        state: ConversationState,
        event: Event,
        *,
        trusted: bool = False,
    ):
        if event.event_id in state.processed_events:
            return "DUPLICATE"

        if event.sequence != state.last_sequence + 1:
            return "INVALID_SEQUENCE"

        if state.ended:
            return "CALL_ENDED"

        state.processed_events.add(event.event_id)
        state.last_sequence = event.sequence

        event_type = event.event_type

        if event_type in self.TRUSTED_EVENTS:
            if not trusted or event.speaker != Speaker.SYSTEM:
                return "UNTRUSTED_EVENT"

        if event_type == "identity_verified":
            state.identity_verified = True
            state.consent_granted = False

        elif event_type == "identity_failed":
            state.identity_verified = False
            state.consent_granted = False

        elif event_type == "consent_granted":
            if state.identity_verified:
                state.consent_granted = True
                state.consent_revoked = False
            else:
                state.consent_granted = False

        elif event_type == "consent_revoked":
            state.consent_granted = False
            state.consent_revoked = True

        elif event_type == "human_requested":
            if event.speaker == Speaker.CUSTOMER:
                state.human_requested = True

        elif event_type == "human_escalated":
            state.human_escalated = True

        elif event_type == "call_ended":
            state.ended = True

        return "APPLIED"
