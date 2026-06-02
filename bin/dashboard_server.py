#!/usr/bin/env python3
"""dashboard_server.py — serve the HTML dashboard + data/ over http (stdlib only).

Serves the workspace root so dashboard/index.html can fetch ../data/*.json, and exposes
a computed /api/summary endpoint. Binds to 127.0.0.1 only (local, private).

Usage:
  python3 bin/dashboard_server.py            # http://127.0.0.1:8765/dashboard/
  python3 bin/dashboard_server.py --port 9999
"""
import json
import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "bin"))
import state  # noqa: E402


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.split("?")[0] == "/api/summary":
            self._json(self._summary())
            return
        return super().do_GET()

    def _summary(self):
        s = state.summary()
        s["run_state"] = state.load("run-state", {})
        s["recent_applications"] = sorted(
            state.load("applications", {}).get("applications", []),
            key=lambda a: a.get("created_at", ""), reverse=True)[:10]
        s["resumes"] = state.load("resumes", {}).get("resumes", [])[-10:]
        # portal connection status derived from job_portals/*.md presence + run-state
        pdir = os.path.join(ROOT, "job_portals")
        portals = [f[:-3] for f in sorted(os.listdir(pdir))
                   if f.endswith(".md") and not f.startswith("_")] if os.path.isdir(pdir) else []
        s["portals"] = portals
        return s

    def _json(self, obj):
        body = json.dumps(obj, indent=2).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass  # quiet


def main(argv):
    port = 8765
    if "--port" in argv:
        port = int(argv[argv.index("--port") + 1])
    handler = partial(Handler, directory=ROOT)
    httpd = ThreadingHTTPServer(("127.0.0.1", port), handler)
    print(f"Dashboard: http://127.0.0.1:{port}/dashboard/")
    print(f"API:       http://127.0.0.1:{port}/api/summary")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        httpd.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
