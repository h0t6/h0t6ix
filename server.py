from __future__ import annotations

from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path

from trading_bot.engine import TradingEngine

ROOT = Path(__file__).parent
WEB_ROOT = ROOT / "web"
ENGINE = TradingEngine()


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_ROOT), **kwargs)

    def _json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/api/status":
            self._json(ENGINE.status_payload())
            return
        if self.path == "/api/market":
            self._json(ENGINE.market_payload())
            return
        return super().do_GET()

    def do_POST(self) -> None:
        if self.path != "/api/settings":
            self._json({"error": "not found"}, status=HTTPStatus.NOT_FOUND)
            return

        content_length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(content_length) if content_length else b"{}"
        try:
            data = json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError:
            self._json({"error": "invalid json"}, status=HTTPStatus.BAD_REQUEST)
            return

        config = ENGINE.update_settings(data)
        self._json({"ok": True, "config": config})


def run() -> None:
    host, port = "0.0.0.0", 8000
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"Dashboard: http://localhost:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run()
