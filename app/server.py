"""GET /health at the root; the page and the menu under BASE_PATH (empty locally, e.g. /slot-1 on dev)."""

import html
import json
import os
import socketserver
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MENU = [
    {"id": 1, "name": "Espresso", "category": "coffee", "price": "3.00"},
    {"id": 2, "name": "Flat white", "category": "coffee", "price": "4.20"},
    {"id": 3, "name": "Green tea", "category": "tea", "price": "3.50"},
    {"id": 4, "name": "Butter croissant", "category": "pastry", "price": "2.80"},
]


def base_path(raw: str | None) -> str:
    """'' or '/prefix' without a trailing slash."""
    raw = (raw or "").strip().rstrip("/")
    return "" if not raw else raw if raw.startswith("/") else "/" + raw


def page(base: str) -> str:
    rows = "".join(f"<li>{html.escape(i['name'])} · {i['price']}</li>" for i in MENU)
    return (f"<!doctype html><html><head><meta charset='utf-8'><title>Menu</title></head><body><h1>Menu</h1>"
            f"<ul>{rows}</ul><p><a href='{html.escape(base)}/menu'>JSON</a></p></body></html>")


def make_handler(base: str) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802
            path = self.path.split("?", 1)[0]
            if path == "/health":
                return self._json(200, {"status": "ok"})
            if base and path == base:
                return self._redirect(base + "/")
            if not path.startswith(base + "/"):
                return self._json(404, {"error": "not_found"})
            rest = path[len(base):]
            if rest == "/":
                return self._send(200, "text/html; charset=utf-8", page(base).encode())
            if rest == "/menu":
                return self._json(200, MENU)
            if rest.startswith("/menu/"):
                item = next((i for i in MENU if str(i["id"]) == rest[len("/menu/"):]), None)
                return self._json(200, item) if item else self._json(404, {"error": "not_found"})
            return self._json(404, {"error": "not_found"})

        def _json(self, status: int, body: object) -> None:
            self._send(status, "application/json", json.dumps(body).encode())

        def _redirect(self, to: str) -> None:
            self.send_response(301)
            self.send_header("Location", to)
            self.send_header("Content-Length", "0")
            self.end_headers()

        def _send(self, status: int, kind: str, body: bytes) -> None:
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, fmt: str, *args: object) -> None:
            print(f"{self.address_string()} {fmt % args}", flush=True)

    return Handler


class Server(ThreadingHTTPServer):
    def server_bind(self) -> None:
        # HTTPServer's own looks up the host's name (socket.getfqdn), which can take seconds without DNS.
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = self.server_address[:2]


def make_server(port: int, base: str) -> Server:
    return Server(("0.0.0.0", port), make_handler(base))


def serve() -> None:
    server = make_server(int(os.environ.get("PORT") or 8080), base_path(os.environ.get("BASE_PATH")))
    print(f"listening on {server.server_address[1]}", flush=True)
    server.serve_forever()
