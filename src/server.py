import json
import os
import signal
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

from prometheus_client import (
    CONTENT_TYPE_LATEST,
    Counter,
    Histogram,
    generate_latest,
)

NOTES = ["alpha", "beta", "gamma", "delta"]

GREETING = os.environ.get("GREETING", "")
API_KEY = os.environ.get("API_KEY", "")

# Counts HTTP requests
REQUESTS = Counter(
    "http_requests_total",
    "Requests served, by method, route and status code.",
    ["method", "route", "code"],
)

# Measures request duration
DURATION = Histogram(
    "http_request_duration_seconds",
    "Time to answer a request, in seconds.",
    ["method", "route"],
)

# Fixed set of routes to avoid unlimited Prometheus labels
ROUTES = {"/", "/healthz", "/notes", "/config", "/metrics"}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        start = time.perf_counter()

        if self.path == "/healthz":
            code, body, ctype = 200, b"ok", "text/plain"

        elif self.path == "/":
            message = f"{GREETING} - notes service" if GREETING else "notes service"
            code, body, ctype = 200, message.encode(), "text/plain"

        elif self.path == "/notes":
            code, body, ctype = 200, str(len(NOTES)).encode(), "text/plain"

        elif self.path == "/config":
            if API_KEY:
                code, body = 200, b"API key configured"
            else:
                code, body = 503, b"API key missing"
            ctype = "text/plain"

        elif self.path == "/metrics":
            code, body, ctype = 200, generate_latest(), CONTENT_TYPE_LATEST

        else:
            code, body, ctype = 404, b"not found", "text/plain"

        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

        seconds = time.perf_counter() - start
        route = self.path if self.path in ROUTES else "unmatched"

        REQUESTS.labels("GET", route, str(code)).inc()
        DURATION.labels("GET", route).observe(seconds)

        print(json.dumps({
            "level": "info",
            "msg": "request",
            "method": "GET",
            "route": route,
            "status": code,
            "duration_s": round(seconds, 4),
        }), flush=True)

    def log_message(self, *args):
        pass


def make_server(port):
    return HTTPServer(("0.0.0.0", port), Handler)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda signum, frame: sys.exit(0))

    port = int(os.environ.get("PORT", "8080"))
    server = make_server(port)

    host, port = server.server_address[:2]
    print(json.dumps({
        "level": "info",
        "msg": f"notes service listening on {host}:{port}",
    }), flush=True)

    server.serve_forever()
