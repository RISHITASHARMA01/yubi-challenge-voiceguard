import sqlite3
import unittest
import test_audit_store as fixtures

class AuditChainTests(unittest.TestCase):
    setUp = fixtures.AuditStoreTests.setUp
    tearDown = fixtures.AuditStoreTests.tearDown
    payload = fixtures.AuditStoreTests.payload
    def test_middle_deletion(self):
        for i in range(3): self.service.audit(self.payload(str(i)))
        with sqlite3.connect(self.path) as conn:
            conn.execute("DELETE FROM audits WHERE call_id='1'")
        self.assertTrue(self.store.verify_integrity())

    def test_tail_deletion_checkpoint(self):
        for i in range(3): self.service.audit(self.payload(str(i)))
        checkpoint = self.store.checkpoint()
        with sqlite3.connect(self.path) as conn:
            conn.execute("DELETE FROM audits WHERE call_id='2'")
        self.assertIn("CHECKPOINT_MISMATCH", self.store.verify_integrity(checkpoint))

    def test_checkpoint_valid(self):
        self.service.audit(self.payload())
        self.assertEqual(self.store.verify_integrity(self.store.checkpoint()), [])
