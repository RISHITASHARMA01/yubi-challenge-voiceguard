from .schemas import (
    Call,
    AuditResult,
    Decision,
    ValidationError,
)
from .state_machine import (
    ConversationState,
    StateMachine,
)
from .policy_engine import PolicyEngine
from .decision_engine import make_decision
from .risk_scoring import calculate_risk


class CallProcessor:

    def __init__(self, config):
        self.config = config
        self.engine = PolicyEngine(config)
        self.machine = StateMachine()

    def process(
        self,
        call: Call,
        *,
        trusted_event_ids=frozenset(),
    ) -> AuditResult:

        state = ConversationState()
        violations = []
        seen = {}

        for event in call.events:

            previous = seen.get(event.event_id)

            if previous is not None:

                if previous != event:
                    raise ValidationError(
                        "Conflicting duplicate event"
                    )

                continue

            seen[event.event_id] = event

            if event.sequence != state.last_sequence + 1:
                raise ValidationError(
                    "Invalid event sequence"
                )

            if state.ended:
                raise ValidationError(
                    "Event received after call ended"
                )

            violations.extend(
                self.engine.evaluate(state, event)
            )

            outcome = self.machine.apply(
                state,
                event,
                trusted=(
                    event.event_id in trusted_event_ids
                ),
            )

            if outcome == "UNTRUSTED_EVENT":

                violation = self.engine.violation(
                    "P016",
                    event,
                )

                if violation is not None:
                    violations.append(violation)

            elif outcome != "APPLIED":
                raise ValidationError(
                    "Invalid state transition"
                )

        decision = make_decision(
            violations,
            self.config
        )

        if (
            state.human_requested
            and not state.human_escalated
            and decision == Decision.PASS
        ):
            decision = Decision.REVIEW

        return AuditResult(
            call_id=call.call_id,
            decision=decision,
            violations=violations,
            risk_score=calculate_risk(violations),
            policy_version=self.config.version,
        )
