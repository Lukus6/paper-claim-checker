#!/usr/bin/env python3
"""49 HTTP API: local claim-check service, stdlib only, reuses checker_v3.check verbatim
(no simplified re-implementation). Binds 127.0.0.1 only; no auth (local tool, do not expose).
  GET  /health            -> {"ok": true, "engine": "checker_v3"}
  POST /check             -> {"claim": "...", "source": "..."} => checker_v3 result dict
  POST /check/batch       -> {"items": [{"claim","source"}, ...]} => {"results": [...]}
Run: python3 api_server.py [port=8765]"""
import json, os, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")))
from checker_v3 import check  # the real v3 engine, unmodified

class H(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body))); self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self.path == "/health":
            self._send(200, {"ok": True, "engine": "checker_v3.check", "version": "v3"})
        else:
            self._send(404, {"error": "not found", "routes": ["GET /health", "POST /check", "POST /check/batch"]})
    def do_POST(self):
        try:
            n = int(self.headers.get("Content-Length", 0))
            if n > 2_000_000: return self._send(413, {"error": "body too large (>2MB)"})
            data = json.loads(self.rfile.read(n) or b"{}")
        except Exception as e:
            return self._send(400, {"error": f"bad json: {e}"})
        if self.path == "/check":
            claim, source = data.get("claim", ""), data.get("source", "")
            if not claim or not source:
                return self._send(400, {"error": "claim and source are required"})
            self._send(200, check(claim, source))
        elif self.path == "/check/batch":
            items = data.get("items", [])
            if not isinstance(items, list) or len(items) > 200:
                return self._send(400, {"error": "items must be a list of <=200"})
            self._send(200, {"results": [check(i.get("claim",""), i.get("source","")) for i in items]})
        else:
            self._send(404, {"error": "not found"})
    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (self.command, self.path))

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    print(f"listening on http://127.0.0.1:{port}", flush=True)
    HTTPServer(("127.0.0.1", port), H).serve_forever()
