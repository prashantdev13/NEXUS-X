import json
import sys
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CENTRAL = PROJECT_ROOT / "01_CENTRAL_BRAIN"

sys.path.insert(0, str(CENTRAL))

from runtime_integration_v7 import NexusRuntimeIntegrationV7

runtime = NexusRuntimeIntegrationV7()
initialization = runtime.initialize()

if initialization.get("status") not in ("INITIALIZED", "ALREADY_INITIALIZED"):
    raise RuntimeError("NEXUS Runtime initialization failed")

if initialization.get("execution_allowed") is not False:
    raise RuntimeError("Execution safety validation failed")

WEB_ROOT = Path(__file__).resolve().parent

class NexusHandler(BaseHTTPRequestHandler):

    def send_data(self, data, content_type):
        body = data if isinstance(data, bytes) else data.encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; script-src 'self'; "
            "style-src 'self'; connect-src 'self'; "
            "object-src 'none'; base-uri 'none'; frame-ancestors 'none'"
        )
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, data):
        self.send_data(
            json.dumps(data, ensure_ascii=False).encode("utf-8"),
            "application/json; charset=utf-8"
        )

    def do_GET(self):

        path = urlsplit(self.path).path

        if path == "/api/health":

            components = runtime.components
            security = components.get("security_adapter")
            memory = components.get("memory_manager")

            self.send_json({
                "status": "ONLINE",
                "runtime_version": runtime.VERSION,
                "memory_version": getattr(memory, "VERSION", "UNKNOWN"),
                "security_version": getattr(security, "VERSION", "UNKNOWN"),
                "execution_allowed": False
            })
            return

        if path == "/api/self-test":

            report = runtime.run_self_test()
            self.send_json(report)
            return

        allowed = {
            "/": "index.html",
            "/index.html": "index.html",
            "/styles.css": "styles.css",
            "/app.js": "app.js"
        }

        filename = allowed.get(path)

        if filename is None:
            self.send_error(404, "Not Found")
            return

        file_path = WEB_ROOT / filename

        if not file_path.is_file():
            self.send_error(404, "Asset Not Found")
            return

        content_types = {
            ".html": "text/html; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".js": "application/javascript; charset=utf-8"
        }

        self.send_data(
            file_path.read_bytes(),
            content_types[file_path.suffix]
        )

    def log_message(self, format_string, *args):
        print("[NEXUS WEB]", format_string % args)


if __name__ == "__main__":

    host = "127.0.0.1"
    port = 8765

    print("NEXUS X WEB PORTAL")
    print("Runtime:", runtime.VERSION)
    print("Binding:", host)
    print("Port:", port)
    print("Execution: DISABLED")
    print("Local URL: http://127.0.0.1:8765")
    print("Press CTRL+C to stop.")

    server = ThreadingHTTPServer((host, port), NexusHandler)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nNEXUS local server stopped.")
    finally:
        server.server_close()
