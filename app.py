"""Gridline local demo server: serves the website and the trained complaint classifier."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import json
import mimetypes

from gridline_ai import process_complaint

ROOT = Path(__file__).resolve().parent
DISPATCH_MAP = {
    "Drainage": "water_leak",
    "Roads & Street Infrastructure": "pothole",
}

class GridlineHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def _json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/ai/health":
            return self._json(200, {
                "local_ready": True,
                "prune_ready": False,
                "gnani_ready": False,
                "model": "Gridline trained complaint classifier"
            })
        if self.path in ("/", "/index.html"):
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self):
        if self.path == "/api/ai/transcribe":
            return self._json(501, {
                "error": "Voice transcription is not connected in this demo. Please type the report."
            })
        if self.path != "/api/ai/review":
            return self._json(404, {"error": "Endpoint not found."})

        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 20000:
                return self._json(413, {"error": "Please send a report under 2,000 characters."})
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            report = str(payload.get("report", "")).strip()
            if not report or len(report) > 2000:
                return self._json(400, {"error": "Enter a report between 1 and 2,000 characters."})

            result = process_complaint(report)
            predicted = result.get("predicted_category")
            mapped = DISPATCH_MAP.get(predicted)
            urgency = payload.get("urgency", 3)
            try:
                urgency = int(urgency)
            except (TypeError, ValueError):
                urgency = 0

            suggestion = None
            message = "This category has no validated simulator mapping, so it needs manual review."
            if result.get("review_status") == "Automatic Prediction" and mapped:
                if urgency < 1 or urgency > 5:
                    return self._json(400, {"error": "Choose a dispatch urgency from 1 to 5."})
                suggestion = {"category": mapped, "urgency": urgency}
                message = "Supported category mapping. Review the report and urgency before applying."

            return self._json(200, {
                "source": "local",
                "suggestion": suggestion,
                "local": result,
                "message": message
            })
        except json.JSONDecodeError:
            return self._json(400, {"error": "The request was not valid JSON."})
        except Exception as exc:
            return self._json(500, {"error": "The classifier could not process this report."})

    def log_message(self, fmt, *args):
        print("[Gridline] " + (fmt % args))

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Run the Gridline demo website.")
    parser.add_argument("--host", default="127.0.0.1", help="Use 0.0.0.0 when deploying.")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    server = ThreadingHTTPServer((args.host, args.port), GridlineHandler)
    print(f"Gridline is running at http://127.0.0.1:{args.port}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\\nGridline server stopped.")
    finally:
        server.server_close()
