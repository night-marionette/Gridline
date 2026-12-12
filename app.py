
"""Gridline web server with local classification and optional Prune/Gemini explanation."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import json
import os

from gridline_ai import process_complaint

ROOT = Path(__file__).resolve().parent
DISPATCH_MAP = {
    "Drainage": "water_leak",
    "Roads & Street Infrastructure": "pothole",
}
PRUNE_BASE_URL = os.environ.get("PRUNE_BASE_URL", "https://api.withprune.com/v1").rstrip("/")
PRUNE_MODEL = os.environ.get("PRUNE_MODEL", "gemini-flash-lite-latest")


def get_prune_explanation(report, result):
    """Ask Gemini through Prune for an explanation; never let it change dispatch decisions."""
    api_key = os.environ.get("PRUNE_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Prune is not configured. Add PRUNE_API_KEY in Render environment variables.")

    reasons = result.get("reason") or []
    prompt = (
        "Explain the local classifier's result in 1-2 short, plain-language sentences. "
        "Only explain the category and evidence supplied below. Do not change the category, "
        "invent facts, assign urgency, claim an emergency, or recommend skipping human review. "
        "Do not decide whether a report needs review.\n\n"
        f"Resident report: {report}\n"
        f"Local predicted category: {result.get('predicted_category')}\n"
        f"Model score (not a calibrated probability): {result.get('score')}\n"
        f"Attention indicator (keyword-based, not an emergency assessment): {result.get('attention_level')}\n"
        f"Detected reason keywords: {', '.join(map(str, reasons)) if reasons else 'none'}"
    )
    body = json.dumps({
        "model": PRUNE_MODEL,
        "messages": [
            {
                "role": "system",
                "content": "Be concise and factual. Never assign dispatch urgency or decide whether human review is needed."
            },
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.2,
        "max_tokens": 140,
    }).encode("utf-8")

    request = Request(
        f"{PRUNE_BASE_URL}/chat/completions",
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "X-Prune-Feature-Id": "gridline_complaint_explanation",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=18) as response:
            data = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read(1200).decode("utf-8", errors="replace")
        raise RuntimeError(
            f"Prune request failed (HTTP {exc.code}): {detail[:500]}"
        ) from exc
    except (URLError, TimeoutError) as exc:
        raise RuntimeError(
            f"Prune could not be reached: {str(exc)[:300]}"
        ) from exc

    # Read Gemini's native response format.
    candidates = data.get("candidates") or []
    if candidates:
        parts = candidates[0].get("content", {}).get("parts", [])
        explanation = " ".join(
            part.get("text", "")
            for part in parts
            if isinstance(part, dict) and part.get("text")
        ).strip()

        if explanation:
            return explanation, data.get("prune_metadata")

    # Also support OpenAI-compatible responses.
    choices = data.get("choices") or []
    if choices:
        message = choices[0].get("message", {}).get("content", "")

        if isinstance(message, list):
            message = " ".join(
                part.get("text", "")
                for part in message
                if isinstance(part, dict)
            )

        explanation = str(message).strip()

        if explanation:
            return explanation, data.get("prune_metadata")

    raise RuntimeError(
        f"Prune returned no readable explanation: {str(data)[:500]}"
    )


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
                "prune_ready": bool(os.environ.get("PRUNE_API_KEY", "").strip()),
                "gnani_ready": False,
                "model": "Gridline trained complaint classifier",
                "explanation_provider": (
                    "Gemini via Prune"
                    if os.environ.get("PRUNE_API_KEY", "").strip()
                    else None
                ),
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
                return self._json(413, {
                    "error": "Please send a report under 2,000 characters."
                })

            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            report = str(payload.get("report", "")).strip()

            if not report or len(report) > 2000:
                return self._json(400, {
                    "error": "Enter a report between 1 and 2,000 characters."
                })

            result = process_complaint(report)
            predicted = result.get("predicted_category")
            mapped = DISPATCH_MAP.get(predicted)
            urgency = payload.get("urgency", 3)

            try:
                urgency = int(urgency)
            except (TypeError, ValueError):
                urgency = 0

            suggestion = None
            message = (
                "This category has no validated simulator mapping, "
                "so it needs manual review."
            )

            if result.get("review_status") == "Automatic Prediction" and mapped:
                if urgency < 1 or urgency > 5:
                    return self._json(400, {
                        "error": "Choose a dispatch urgency from 1 to 5."
                    })

                suggestion = {
                    "category": mapped,
                    "urgency": urgency,
                }
                message = (
                    "Supported category mapping. Review the report "
                    "and urgency before applying."
                )

            response_payload = {
                "source": "local",
                "suggestion": suggestion,
                "local": result,
                "message": message,
            }

            if payload.get("provider") == "prune":
                try:
                    explanation, metadata = get_prune_explanation(report, result)
                    response_payload["prune_explanation"] = explanation
                    response_payload["prune_metadata"] = metadata

                except Exception as exc:
                    # Prune is optional. Local classification still works if it fails.
                    print(f"[Gridline] Prune explanation unavailable: {exc}")
                    response_payload["prune_error"] = (
                        f"Prune error: {str(exc)[:700]} "
                        "The Gridline classification is still available."
                    )

            return self._json(200, response_payload)

        except json.JSONDecodeError:
            return self._json(400, {
                "error": "The request was not valid JSON."
            })

        except Exception:
            return self._json(500, {
                "error": "The classifier could not process this report."
            })

    def log_message(self, fmt, *args):
        print("[Gridline] " + (fmt % args))


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Run the Gridline demo website."
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Use 0.0.0.0 when deploying."
    )
    parser.add_argument(
        "--port",
        type=int,
        default=int(os.environ.get("PORT", "8000"))
    )

    args = parser.parse_args()
    server = ThreadingHTTPServer((args.host, args.port), GridlineHandler)

    print(f"Gridline is running on port {args.port}")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nGridline server stopped.")
    finally:
        server.server_close()
