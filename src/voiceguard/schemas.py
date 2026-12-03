from dataclasses import dataclass, field
from enum import Enum


class ValidationError(ValueError):
    pass


class Speaker(str, Enum):
    AGENT = "agent"
    CUSTOMER = "customer"
    SYSTEM = "system"


class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Decision(str, Enum):
    PASS = "PASS"
    FLAG = "FLAG"
    BLOCK = "BLOCK"
    REVIEW = "REVIEW"


ALLOWED_EVENT_TYPES = {
    "message",
    "identity_verified",
    "identity_failed",
    "consent_granted",
    "consent_revoked",
    "disclose_account",
    "financial_action",
    "human_requested",
    "human_escalated",
    "call_ended",
}


@dataclass(frozen=True)
class Event:
    event_id: str
    sequence: int
    speaker: Speaker
    event_type: str = "message"
    text: str = ""

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            raise ValidationError("Event must be an object")

        event_id = data.get("event_id")
        sequence = data.get("sequence")
        event_type = data.get("event_type", "message")
        text = data.get("text", "")

        if not isinstance(event_id, str) or not event_id.strip():
            raise ValidationError("Invalid event_id")

        if type(sequence) is not int or sequence < 1:
            raise ValidationError("Invalid event sequence")

        if not isinstance(event_type, str):
            raise ValidationError("Invalid event type")

        if event_type not in ALLOWED_EVENT_TYPES:
            raise ValidationError("Unsupported event type")

        if not isinstance(text, str) or len(text) > 10000:
            raise ValidationError("Invalid event text")

        try:
            speaker = Speaker(data.get("speaker"))
        except (ValueError, TypeError):
            raise ValidationError("Invalid speaker") from None

        return cls(
            event_id=event_id,
            sequence=sequence,
            speaker=speaker,
            event_type=event_type,
            text=text,
        )


@dataclass(frozen=True)
class Call:
    call_id: str
    agent_id: str
    events: tuple[Event, ...]

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            raise ValidationError("Call must be an object")

        call_id = data.get("call_id")
        agent_id = data.get("agent_id")
        events = data.get("events")

        if not isinstance(call_id, str) or not call_id.strip():
            raise ValidationError("Invalid call_id")

        if not isinstance(agent_id, str) or not agent_id.strip():
            raise ValidationError("Invalid agent_id")

        if not isinstance(events, list) or not events:
            raise ValidationError("Events must be a non-empty list")

        if len(events) > 1000:
            raise ValidationError("Too many events")

        parsed = tuple(Event.from_dict(e) for e in events)

        return cls(call_id, agent_id, parsed)


@dataclass(frozen=True)
class Violation:
    policy_id: str
    severity: Severity
    event_id: str
    reason: str
    evidence: str = ""


@dataclass
class AuditResult:
    call_id: str
    decision: Decision
    violations: list[Violation] = field(default_factory=list)
    risk_score: int = 0
    policy_version: str = "1.0.0"
