import json
import secrets

from dataclasses import asdict
from http.server import BaseHTTPRequestHandler
from http.server import HTTPServer
from pathlib import Path
from uuid import uuid4

from voiceguard.authentication import EventAuthenticator
from voiceguard.config import PolicyConfig
from voiceguard.ingestion import SecureIngestion
from voiceguard.processor import CallProcessor
from voiceguard.schemas import ValidationError


ROOT = Path(__file__).resolve().parent.parent

CONFIG = PolicyConfig.load(
    ROOT / "policies/safety_policies.json"
)

INGESTION = SecureIngestion(
    CallProcessor(CONFIG),
    EventAuthenticator(secrets.token_bytes(32)),
)

MAX_BODY = 65536


def load_report(relative_path):

    path = ROOT / relative_path

    if not path.exists():
        return None

    return json.loads(path.read_text())


class DashboardHandler(BaseHTTPRequestHandler):

    def send_content(self, status, content, content_type):

        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; "
            "script-src 'self'; "
            "style-src 'self'; "
            "frame-ancestors 'none'; "
            "base-uri 'none'"
        )
        self.end_headers()
        self.wfile.write(content)

    def send_json(self, status, payload):

        content = json.dumps(payload).encode("utf-8")

        self.send_content(
            status,
            content,
            "application/json; charset=utf-8"
        )

    def do_GET(self):

        static_files = {
            "/": ("index.html", "text/html"),
            "/style.css": ("style.css", "text/css"),
            "/app.js": ("app.js", "application/javascript"),
        }

        if self.path in static_files:

            filename, content_type = static_files[self.path]
            path = ROOT / "dashboard" / filename

            if not path.exists():
                self.send_json(404, {"error": "File not found"})
                return

            self.send_content(
                200,
                path.read_bytes(),
                content_type + "; charset=utf-8"
            )
            return

        if self.path == "/api/health":

            self.send_json(200, {
                "status": "healthy",
                "policy_version": CONFIG.version,
            })
            return

        if self.path == "/api/policies":

            self.send_json(200, {
                "version": CONFIG.version,
                "policies": [
                    asdict(policy)
                    for policy in CONFIG.policies.values()
                ],
            })
            return

        if self.path == "/api/reports":

            self.send_json(200, {
                "benchmarks": {
                    path.stem: json.loads(path.read_text())
                    for path in sorted(
                        (ROOT / "benchmarks/results/v1.3.0")
                        .glob("*.json")
                    )
                },
                "baseline": load_report(
                    "evaluation/results/baseline_v1.1.0.json"
                ),
                "development": load_report(
                    "evaluation/results/development_v1.3.0.json"
                ),
                "holdout": load_report(
                    "evaluation/results/fresh_review_v1.3.0.json"
                ),
            })
            return

        self.send_json(404, {"error": "Not found"})

    def do_POST(self):

        if self.path != "/api/audit":
            self.send_json(404, {"error": "Not found"})
            return

        try:

            if self.headers.get_content_type() != "application/json":
                self.send_json(415, {
                    "error": "JSON content required"
                })
                return

            length = int(
                self.headers.get("Content-Length", "0")
            )

            if length <= 0 or length > MAX_BODY:
                self.send_json(413, {
                    "error": "Invalid request size"
                })
                return

            body = json.loads(self.rfile.read(length))

            if not isinstance(body, dict):
                raise ValidationError("Expected JSON object")

            speaker = body.get("speaker", "agent")
            text = body.get("text", "")

            if speaker not in ("agent", "customer"):
                raise ValidationError("Invalid speaker")

            if not isinstance(text, str) or not text.strip():
                raise ValidationError("Text is required")

            payload = {
                "call_id": str(uuid4()),
                "agent_id": "dashboard-demo",
                "events": [{
                    "event_id": "e1",
                    "sequence": 1,
                    "speaker": speaker,
                    "event_type": "message",
                    "text": text,
                }],
            }

            result = INGESTION.audit(payload)

            self.send_json(200, asdict(result))

        except (ValueError, TypeError, ValidationError):
            self.send_json(400, {
                "error": "Invalid audit request"
            })

        except Exception:
            self.send_json(500, {
                "error": "Audit processing failed"
            })


def main():

    server = HTTPServer(
        ("127.0.0.1", 8085),
        DashboardHandler,
    )

    print("VoiceGuard AI Dashboard")
    print("http://127.0.0.1:8085")
    print("Local demonstration only. Press Ctrl+C to stop.")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
