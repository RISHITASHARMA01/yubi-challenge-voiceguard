import hashlib
import hmac
import json
import sqlite3

from contextlib import closing
from dataclasses import asdict
from datetime import datetime, timezone

from .schemas import ValidationError


def canonical_json(value):
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
    )


class AuditStore:

    def __init__(self, path, secret):
        if not isinstance(secret, bytes) or len(secret) < 32:
            raise ValueError("Audit key must be at least 32 bytes")

        self.path = str(path)
        self.secret = secret

        with closing(self.connect()) as conn:
            conn.execute("PRAGMA journal_mode=WAL")

            conn.execute("""
                CREATE TABLE IF NOT EXISTS audits (
                    call_id TEXT PRIMARY KEY,
                    input_hash TEXT NOT NULL,
                    result_json TEXT NOT NULL,
                    record_mac TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

            conn.commit()

    def connect(self):
        conn = sqlite3.connect(
            self.path,
            timeout=30,
        )

        conn.execute("PRAGMA busy_timeout=30000")

        return conn

    def fingerprint(self, payload):
        return hmac.new(
            self.secret,
            b"voiceguard-input-v1:" +
            canonical_json(payload).encode(),
            hashlib.sha256,
        ).hexdigest()

    def record_mac(
        self, call_id, input_hash,
        result_json, created_at
    ):
        content = canonical_json([
            "voiceguard-record-v1",
            call_id,
            input_hash,
            result_json,
            created_at,
        ])

        return hmac.new(
            self.secret,
            content.encode(),
            hashlib.sha256,
        ).hexdigest()

    def save(self, payload, result):

        input_hash = self.fingerprint(payload)
        result_json = canonical_json(asdict(result))

        created_at = datetime.now(
            timezone.utc
        ).isoformat()

        mac = self.record_mac(
            result.call_id,
            input_hash,
            result_json,
            created_at,
        )

        with closing(self.connect()) as conn:

            with conn:
                conn.execute("BEGIN IMMEDIATE")

                existing = conn.execute("""
                    SELECT input_hash, result_json,
                           record_mac, created_at
                    FROM audits
                    WHERE call_id = ?
                """, (result.call_id,)).fetchone()

                if existing:
                    old_hash, old_json, old_mac, old_time = existing

                    expected = self.record_mac(
                        result.call_id,
                        old_hash,
                        old_json,
                        old_time,
                    )

                    if not hmac.compare_digest(
                        expected, old_mac
                    ):
                        raise ValidationError(
                            "Audit record integrity failure"
                        )

                    if old_hash != input_hash:
                        raise ValidationError(
                            "Conflicting call identifier"
                        )

                    if old_json != result_json:
                        raise ValidationError(
                            "Audit result changed"
                        )

                    return "DUPLICATE"

                conn.execute("""
                    INSERT INTO audits
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    result.call_id,
                    input_hash,
                    result_json,
                    mac,
                    created_at,
                ))

                return "INSERTED"

    def count(self):
        with closing(self.connect()) as conn:
            return conn.execute(
                "SELECT COUNT(*) FROM audits"
            ).fetchone()[0]

    def verify_integrity(self):
        invalid = []

        with closing(self.connect()) as conn:
            rows = conn.execute("""
                SELECT call_id, input_hash,
                       result_json, record_mac,
                       created_at
                FROM audits
            """)

            for call_id, digest, result, mac, created in rows:

                expected = self.record_mac(
                    call_id, digest, result, created
                )

                if not hmac.compare_digest(expected, mac):
                    invalid.append(call_id)

        return invalid
