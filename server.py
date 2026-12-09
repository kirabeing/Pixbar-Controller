#!/usr/bin/env python3
"""Pixbar Controller - tiny local server (Python 3.8+, no dependencies).

Serves the control page and forwards requests to the clock, so the browser
does not run into CORS / mixed-content limits.

    python3 server.py            # then open http://localhost:8765
    python3 server.py --port 9000
"""
import argparse
import ipaddress
import os
import re
import sys
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
HOST_RE = re.compile(r"^[A-Za-z0-9.-]+(:\d{1,5})?$")


def host_allowed(host: str) -> bool:
    """Only forward to devices on the local network (never the open internet)."""
    if not HOST_RE.match(host):
        return False
    name = host.split(":")[0]
    try:
        ip = ipaddress.ip_address(name)
        return ip.is_private or ip.is_link_local
    except ValueError:
        return name.lower().endswith(".local") or name.lower().startswith("awtrix")


class Handler(BaseHTTPRequestHandler):
    server_version = "PixbarController/1.0"

    def log_message(self, fmt, *args):
        sys.stderr.write("[pixbar] " + (fmt % args) + "\n")

    def _send(self, code, body=b"", ctype="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _serve_index(self):
        with open(os.path.join(HERE, "index.html"), "rb") as f:
            self._send(200, f.read(), "text/html; charset=utf-8")

    def _proxy(self):
        host = self.headers.get("X-Clock-Host", "").strip()
        if not host_allowed(host):
            return self._send(400, b'{"error":"clock address missing or not a local-network address"}')
        path = self.path[len("/proxy"):] or "/"
        length = int(self.headers.get("Content-Length") or 0)
        data = self.rfile.read(length) if length else None
        req = urllib.request.Request(f"http://{host}{path}", data=data, method=self.command)
        for h in ("Content-Type", "Authorization", "X-HTTP-Method-Override"):
            if self.headers.get(h):
                req.add_header(h, self.headers[h])
        try:
            with urllib.request.urlopen(req, timeout=6) as r:
                body = r.read()
                self._send(r.status, body, r.headers.get("Content-Type", "application/json"))
        except urllib.error.HTTPError as e:
            self._send(e.code, e.read(), e.headers.get("Content-Type", "application/json"))
        except Exception as e:  # unreachable, timeout, DNS ...
            msg = str(e).replace('"', "'")
            self._send(502, ('{"error":"could not reach clock: %s"}' % msg).encode())

    def do_GET(self):
        if self.path.startswith("/proxy/"):
            return self._proxy()
        if self.path in ("/", "/index.html"):
            return self._serve_index()
        if self.path in ("/scripts/lava_timer.ax", "/scripts/lava_timer_mini.ax"):
            with open(os.path.join(HERE, self.path.rsplit("/", 1)[1]), "rb") as f:
                return self._send(200, f.read(), "text/plain; charset=utf-8")
        self._send(404, b'{"error":"not found"}')

    do_POST = do_PUT = do_PATCH = do_DELETE = lambda self: (
        self._proxy() if self.path.startswith("/proxy/") else self._send(404, b"{}")
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--bind", default="127.0.0.1", help="use 0.0.0.0 to reach it from your phone")
    a = ap.parse_args()
    srv = ThreadingHTTPServer((a.bind, a.port), Handler)
    print(f"Pixbar Controller running: http://localhost:{a.port}   (Ctrl+C to stop)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
