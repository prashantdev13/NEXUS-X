import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from platform_core_v4_1 import NexusPlatformV41


ROOT = Path(__file__).resolve().parent
DASHBOARD = ROOT / "dashboard"
PLATFORM = NexusPlatformV41()

HOST = "127.0.0.1"
PORT = 8768
MAX_BODY = 20000


class Handler(BaseHTTPRequestHandler):

    def send_json(self, data, status=200):
        payload = json.dumps(
            data,
            ensure_ascii=False
        ).encode("utf-8")

        self.send_response(status)
        self.send_header(
            "Content-Type",
            "application/json; charset=utf-8"
        )
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(payload)

    def read_json(self):
        raw_length = self.headers.get("Content-Length", "0")

        if not raw_length.isdigit():
            raise ValueError("INVALID_CONTENT_LENGTH")

        length = int(raw_length)

        if length <= 0 or length > MAX_BODY:
            raise ValueError("INVALID_BODY_SIZE")

        content_type = (
            self.headers.get("Content-Type", "")
            .split(";")[0]
            .strip()
        )

        if content_type != "application/json":
            raise ValueError("JSON_REQUIRED")

        raw = self.rfile.read(length)

        if len(raw) != length:
            raise ValueError("INCOMPLETE_BODY")

        data = json.loads(raw.decode("utf-8"))

        if not isinstance(data, dict):
            raise ValueError("JSON_OBJECT_REQUIRED")

        return data

    def do_GET(self):
        path = urlparse(self.path).path

        routes = {
            "/api/health": PLATFORM.health,
            "/api/self-test": PLATFORM.self_test,
            "/api/ai/status": PLATFORM.ai.health
        }

        if path in routes:
            try:
                self.send_json(routes[path]())
            except Exception:
                self.send_json(
                    {"status": "INTERNAL_ERROR"},
                    500
                )
            return

        assets = {
            "/": ("index_v4_1.html", "text/html; charset=utf-8"),
            "/dashboard": ("index_v4_1.html", "text/html; charset=utf-8"),
            "/dashboard/": ("index_v4_1.html", "text/html; charset=utf-8"),
            "/index_v4_1.html": ("index_v4_1.html", "text/html; charset=utf-8"),
            "/app_v4_1.js": ("app_v4_1.js", "text/javascript; charset=utf-8")
        }

        if path not in assets:
            self.send_json({"status": "NOT_FOUND"}, 404)
            return

        filename, content_type = assets[path]
        target = DASHBOARD / filename

        try:
            content = target.read_bytes()
        except OSError:
            self.send_json(
                {"status": "ASSET_NOT_FOUND"},
                404
            )
            return

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self):
        path = urlparse(self.path).path

        try:
            data = self.read_json()

            if path == "/api/memory":
                result = PLATFORM.memory.remember(
                    data.get("content"),
                    data.get("category", "development"),
                    data.get("tags", [])
                )

            elif path == "/api/memory/recall":
                result = PLATFORM.memory.recall(
                    data.get("query", ""),
                    data.get("category"),
                    data.get("limit", 10)
                )

            elif path == "/api/research/prepare":
                result = PLATFORM.research.prepare(
                    data.get("query")
                )

            elif path == "/api/workflow":
                result = PLATFORM.collaboration.create_workflow(
                    data.get("title"),
                    data.get("description")
                )

            elif path == "/api/security/inspect":
                result = PLATFORM.security.inspect(
                    data.get("content")
                )

            elif path == "/api/ai/generate":
                result = PLATFORM.ai.generate(
                    data.get("prompt"),
                    data.get("model")
                )

            else:
                self.send_json(
                    {"status": "NOT_FOUND"},
                    404
                )
                return

            self.send_json(result)

        except (
            ValueError,
            TypeError,
            KeyError,
            UnicodeDecodeError
        ):
            self.send_json({
                "status": "INVALID_REQUEST",
                "execution_allowed": False
            }, 400)

        except Exception:
            self.send_json({
                "status": "INTERNAL_ERROR",
                "execution_allowed": False
            }, 500)

    def log_message(self, format, *args):
        print("[NEXUS V4.1]", format % args)


if __name__ == "__main__":
    server = ThreadingHTTPServer(
        (HOST, PORT),
        Handler
    )

    server.daemon_threads = True

    print("NEXUS X PLATFORM V4.1.1")
    print("LOCAL URL: http://127.0.0.1:8768")
    print("EXECUTION: DISABLED")
    print("Press CTRL+C to stop.")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        print("NEXUS V4.1.1 SERVER STOPPED")

