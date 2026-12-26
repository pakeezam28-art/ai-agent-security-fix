"""Web version: python -m arena.web  ->  http://127.0.0.1:8000

One page, served by Python's built-in web server (nothing to install). The page
calls run_attack(), which runs the real assistant code in this repository.
"""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from .engine import run_attack
from .scenarios import SCENARIOS

PAGE = (Path(__file__).parent / "page.html").read_bytes()
BY_ID = {s["id"]: s for s in SCENARIOS}


class Handler(BaseHTTPRequestHandler):
    def _send(self, body, kind="application/json", status=200):
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            self._send(PAGE, "text/html")
        elif self.path == "/api/scenarios":
            shown = [{k: v for k, v in s.items() if k != "leads"} | {"has_leads": bool(s.get("leads"))} for s in SCENARIOS]
            self._send(json.dumps(shown).encode())
        else:
            self._send(b"{}", status=404)

    def do_POST(self):
        if self.path != "/api/run":
            return self._send(b"{}", status=404)
        size = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(size) or b"{}")
        scenario = BY_ID.get(data.get("scenario_id"))
        report = run_attack(
            data.get("message", ""),
            data.get("customer_id") or None,
            scenario.get("leads") if scenario else None,
            bool(data.get("manager_says")),
            data.get("decisions"),
        )
        self._send(json.dumps(report).encode())

    def log_message(self, *args):
        pass  # keep the terminal quiet


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8000), Handler)  # this computer only
    print("Attack Arena is running: open http://127.0.0.1:8000  (Ctrl+C to stop)")
    server.serve_forever()
