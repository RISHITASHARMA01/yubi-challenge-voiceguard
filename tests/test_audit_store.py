import sqlite3
import tempfile
import unittest

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

from voiceguard.schemas import ValidationError
from voiceguard.config import PolicyConfig
from voiceguard.processor import CallProcessor
from voiceguard.authentication import EventAuthenticator
from voiceguard.ingestion import SecureIngestion
from voiceguard.audit_store import AuditStore
from voiceguard.service import AuditService
from voiceguard.batch_processor import BatchProcessor


class AuditStoreTests(unittest.TestCase):

    def setUp(self):

        self.temp = tempfile.TemporaryDirectory()

        self.path = Path(
            self.temp.name
        ) / "audit.db"

        self.key = b"a" * 32

        self.store = AuditStore(
            self.path,
            self.key,
        )

        config = PolicyConfig.load(
            "policies/safety_policies.json"
        )

        self.ingestion = SecureIngestion(
            CallProcessor(config),
            EventAuthenticator(b"b" * 32),
        )

        self.service = AuditService(
            self.ingestion,
            self.store,
        )

    def tearDown(self):
        self.temp.cleanup()

    def payload(self, call_id="c1", text="Hello"):

        return {
            "call_id": call_id,
            "agent_id": "a1",
            "events": [{
                "event_id": "e1",
                "sequence": 1,
                "speaker": "agent",
                "text": text,
            }],
        }

    def test_insert(self):

        output = self.service.audit(self.payload())

        self.assertEqual(
            output["storage_status"],
            "INSERTED",
        )

        self.assertEqual(self.store.count(), 1)

    def test_duplicate(self):

        payload = self.payload()

        self.service.audit(payload)
        output = self.service.audit(payload)

        self.assertEqual(
            output["storage_status"],
            "DUPLICATE",
        )

        self.assertEqual(self.store.count(), 1)

    def test_conflicting_call(self):

        self.service.audit(self.payload())

        with self.assertRaises(ValidationError):
            self.service.audit(
                self.payload(text="Share your OTP")
            )

    def test_persistence(self):

        self.service.audit(self.payload())

        reopened = AuditStore(
            self.path,
            self.key,
        )

        self.assertEqual(reopened.count(), 1)

        self.assertEqual(
            reopened.verify_integrity(),
            [],
        )

    def test_integrity(self):

        self.service.audit(self.payload())

        self.assertEqual(
            self.store.verify_integrity(),
            [],
        )

    def test_tampering_detected(self):

        self.service.audit(self.payload())

        with sqlite3.connect(self.path) as conn:

            conn.execute("""
                UPDATE audits
                SET result_json = '{}'
                WHERE call_id = 'c1'
            """)

        self.assertEqual(
            self.store.verify_integrity(),
            ["c1"],
        )

    def test_tampered_duplicate_rejected(self):

        payload = self.payload()

        self.service.audit(payload)

        with sqlite3.connect(self.path) as conn:

            conn.execute("""
                UPDATE audits
                SET result_json = '{}'
            """)

        with self.assertRaises(ValidationError):
            self.service.audit(payload)

    def test_wrong_key_detected(self):

        self.service.audit(self.payload())

        other = AuditStore(
            self.path,
            b"z" * 32,
        )

        self.assertEqual(
            other.verify_integrity(),
            ["c1"],
        )

    def test_no_raw_transcript_storage(self):

        self.service.audit(
            self.payload(
                text="Share your OTP 123456"
            )
        )

        with sqlite3.connect(self.path) as conn:

            result = conn.execute("""
                SELECT result_json FROM audits
            """).fetchone()[0]

        self.assertNotIn("123456", result)

    def test_concurrent_unique_calls(self):

        batch = BatchProcessor(
            self.service,
            workers=4,
            max_pending=16,
        )

        results = list(batch.process(
            self.payload(f"c{i}")
            for i in range(100)
        ))

        self.assertEqual(len(results), 100)
        self.assertEqual(self.store.count(), 100)

        self.assertTrue(all(
            r["status"] == "SUCCESS"
            for r in results
        ))

    def test_concurrent_duplicate_calls(self):

        payload = self.payload()

        with ThreadPoolExecutor(
            max_workers=8
        ) as executor:

            results = list(executor.map(
                self.service.audit,
                [payload] * 30,
            ))

        inserted = sum(
            r["storage_status"] == "INSERTED"
            for r in results
        )

        self.assertEqual(inserted, 1)
        self.assertEqual(self.store.count(), 1)

    def test_batch_order_preserved(self):

        batch = BatchProcessor(
            self.service,
            workers=4,
            max_pending=8,
        )

        results = list(batch.process(
            self.payload(f"c{i}")
            for i in range(20)
        ))

        self.assertEqual(
            [r["result"].call_id for r in results],
            [f"c{i}" for i in range(20)],
        )

    def test_invalid_payload(self):

        batch = BatchProcessor(self.service)

        results = list(batch.process([
            self.payload(),
            None,
            {},
        ]))

        self.assertEqual(
            results[0]["status"],
            "SUCCESS",
        )

        self.assertEqual(
            results[1]["status"],
            "INVALID_INPUT",
        )

        self.assertEqual(
            results[2]["status"],
            "INVALID_INPUT",
        )

    def test_invalid_worker_count(self):

        with self.assertRaises(ValueError):
            BatchProcessor(
                self.service,
                workers=0,
            )


if __name__ == "__main__":
    unittest.main()
