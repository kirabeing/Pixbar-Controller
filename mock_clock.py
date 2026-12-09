#!/usr/bin/env python3
"""Fake clock for testing the controller without hardware.  python3 mock_clock.py  (listens on :8099)"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

STATE = {"apps": {"time": {"enabled": True}, "weather": {"enabled": True}}, "brightness": 80}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _j(self, obj, code=200):
        b = json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n).decode() if n else ""

    def do_GET(self):
        if self.path == "/api/v1/device": return self._j({"currentApp": "time", "brightness": STATE["brightness"], "fps": 30})
        if self.path == "/api/v1/apps": return self._j([{"name": k, **v} for k, v in STATE["apps"].items()])
        if self.path == "/api/v1/display/screen": return self._j([(i * 4919) % 0xFFFFFF if i % 7 == 0 else 0 for i in range(832)])
        self._j({"error": "nf"}, 404)

    def do_PUT(self):
        b = self._body()
        if self.path.startswith("/api/v1/apps/pushed/"):
            STATE["apps"][self.path.rsplit("/", 1)[1]] = {"enabled": True, "payload": json.loads(b)}
            print("PUT app", self.path, b[:120]); return self._j({"ok": True})
        print("PUT", self.path, b[:120]); self._j({"ok": True})

    def do_POST(self):
        b = self._body(); print("POST", self.path, b[:120]); self._j({"ok": True})

    def do_PATCH(self):
        b = self._body(); print("PATCH", self.path, b[:120]); self._j({"ok": True})

    def do_DELETE(self):
        STATE["apps"].pop(self.path.rsplit("/", 1)[1], None); self._j({"ok": True})


ThreadingHTTPServer(("127.0.0.1", 8099), H).serve_forever()
