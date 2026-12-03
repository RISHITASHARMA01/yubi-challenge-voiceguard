import hashlib
import hmac
import json

from .schemas import Call, Event, Speaker
from .state_machine import StateMachine


def canonical_event(call: Call, event: Event) -> bytes:
    payload = {
        "domain": "voiceguard-event-v1",
        "call_id": call.call_id,
        "agent_id": call.agent_id,
        "event_id": event.event_id,
        "sequence": event.sequence,
        "speaker": event.speaker.value,
        "event_type": event.event_type,
        "text": event.text,
    }

    return json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")


class EventAuthenticator:

    def __init__(self, secret: bytes):
        if not isinstance(secret, bytes):
            raise TypeError("Secret must be bytes")

        if len(secret) < 32:
            raise ValueError(
                "Secret must contain at least 32 bytes"
            )

        self._secret = secret

    def sign(self, call: Call, event: Event) -> str:
        return hmac.new(
            self._secret,
            canonical_event(call, event),
            hashlib.sha256,
        ).hexdigest()

    def verify(
        self,
        call: Call,
        event: Event,
        signature: str,
    ) -> bool:

        if not isinstance(signature, str):
            return False

        if len(signature) != 64:
            return False

        try:
            supplied = bytes.fromhex(signature)
        except ValueError:
            return False

        if event.speaker != Speaker.SYSTEM:
            return False

        if event.event_type not in StateMachine.TRUSTED_EVENTS:
            return False

        expected = bytes.fromhex(
            self.sign(call, event)
        )

        return hmac.compare_digest(
            expected,
            supplied,
        )

    def verified_event_ids(
        self,
        call: Call,
        signatures: dict,
    ) -> frozenset:

        if not isinstance(signatures, dict):
            raise ValueError("Invalid signature mapping")

        verified = set()

        for event in call.events:
            signature = signatures.get(
                event.event_id
            )

            if self.verify(call, event, signature):
                verified.add(event.event_id)

        return frozenset(verified)
