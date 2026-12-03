from .schemas import Call, ValidationError
from .authentication import EventAuthenticator
from .processor import CallProcessor


class SecureIngestion:

    def __init__(
        self,
        processor: CallProcessor,
        authenticator: EventAuthenticator,
    ):
        self.processor = processor
        self.authenticator = authenticator

    def audit(self, payload):

        if not isinstance(payload, dict):
            raise ValidationError(
                "Payload must be an object"
            )

        call = Call.from_dict(payload)

        signatures = payload.get(
            "signatures", {}
        )

        if not isinstance(signatures, dict):
            raise ValidationError(
                "Signatures must be an object"
            )

        trusted = (
            self.authenticator.verified_event_ids(
                call,
                signatures,
            )
        )

        return self.processor.process(
            call,
            trusted_event_ids=trusted,
        )
