from .ingestion import SecureIngestion
from .audit_store import AuditStore


class AuditService:

    def __init__(
        self,
        ingestion: SecureIngestion,
        store: AuditStore,
    ):
        self.ingestion = ingestion
        self.store = store

    def audit(self, payload):

        result = self.ingestion.audit(payload)

        storage_status = self.store.save(
            payload,
            result,
        )

        return {
            "result": result,
            "storage_status": storage_status,
        }
