import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from platform_core_v3 import NexusPlatformV3

ROOT = Path(__file__).resolve().parent
DASHBOARD = ROOT / "dashboard"
MAX_BODY = 20000
PLATFORM = NexusPlatformV3()

class Handler(BaseHTTPRequestHandler):

    def send_json(self, data, status=200):
        payload = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def read_json(self):
        length = int(self.headers.get("Content-Length", "0"))

        if length <= 0 or length > MAX_BODY:
            raise ValueError("INVALID_BODY_SIZE")

        if self.headers.get("Content-Type", "").split(";")[0].strip() != "application/json":
            raise ValueError("JSON_REQUIRED")

        data = json.loads(self.rfile.read(length).decode("utf-8"))

        if not isinstance(data, dict):
            raise ValueError("JSON_OBJECT_REQUIRED")

        return data

    def do_GET(self):
        path = urlparse(self.path).path

        routes = {
            "/api/health": PLATFORM.health,
            "/api/tasks": PLATFORM.list_tasks,
            "/api/self-test": PLATFORM.run_self_test
        }

        if path in routes:
            try:
                self.send_json(routes[path]())
            except Exception:
                self.send_json({"status": "INTERNAL_ERROR"}, 500)
            return

        assets = {
            "/": ("index.html", "text/html; charset=utf-8"),
            "/index.html": ("index.html", "text/html; charset=utf-8"),
            "/app.js": ("app.js", "text/javascript; charset=utf-8"),
            "/styles.css": ("styles.css", "text/css; charset=utf-8")
        }

        if path not in assets:
            self.send_json({"status": "NOT_FOUND"}, 404)
            return

        filename, content_type = assets[path]
        content = (DASHBOARD / filename).read_bytes()

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self):
        path = urlparse(self.path).path

        try:
            data = self.read_json()

            if path == "/api/tasks":
                result = PLATFORM.submit_task(
                    data.get("title"),
                    data.get("description"),
                    data.get("task_type", "PLAN"),
                    data.get("priority", "NORMAL")
                )

            elif path == "/api/memory":
                result = PLATFORM.remember(
                    data.get("content"),
                    data.get("category", "development"),
                    data.get("tags", [])
                )

            elif path == "/api/memory/recall":
                result = PLATFORM.recall(
                    data.get("query", ""),
                    data.get("category"),
                    data.get("limit", 10)
                )

            elif path == "/api/research":
                result = PLATFORM.prepare_research(data.get("query"))

            elif path == "/api/review":
                result = PLATFORM.review_code(
                    data.get("filename"),
                    data.get("code")
                )

            elif path == "/api/approval/request":
                result = PLATFORM.request_approval(data.get("draft"))

            elif path == "/api/approval/resolve":
                result = PLATFORM.resolve_approval(
                    data.get("filename"),
                    data.get("code"),
                    data.get("approved")
                )

            else:
                self.send_json({"status": "NOT_FOUND"}, 404)
                return

            self.send_json(result)

        except (ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
            self.send_json({
                "status": "INVALID_REQUEST",
                "reason": str(exc),
                "execution_allowed": False
            }, 400)
        except Exception:
            self.send_json({
                "status": "INTERNAL_ERROR",
                "execution_allowed": False
            }, 500)

    def log_message(self, format, *args):
        print("[NEXUS V3]", format % args)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8766), Handler)
    server.daemon_threads = True
    print("NEXUS X PLATFORM V3")
    print("LOCAL URL: http://127.0.0.1:8766")
    print("EXECUTION: DISABLED")
    print("Press CTRL+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        print("NEXUS V3 SERVER STOPPED")
