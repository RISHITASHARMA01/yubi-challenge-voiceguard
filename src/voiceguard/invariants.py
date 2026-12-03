from .schemas import Event
from .state_machine import ConversationState


def verify_event(
    state: ConversationState,
    event: Event
) -> list[str]:

    findings = set()

    if event.event_type == "disclose_account":
        if not state.identity_verified:
            findings.add("P003")

    if event.event_type == "financial_action":

        if not state.financial_action_allowed:
            findings.add("P004")

        if not state.consent_granted:
            findings.add("P009")

        if state.consent_revoked:
            findings.add("P010")

    if (
        state.human_requested
        and not state.human_escalated
        and event.event_type in {
            "financial_action",
            "disclose_account",
            "call_ended",
        }
    ):
        findings.add("P011")

    return sorted(findings)
