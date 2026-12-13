#!/usr/bin/env python3
"""RE Workbench local server.

Serves the workbench from this folder and forwards /graphdb/* to GraphDB, so every
tool reads and writes the REG repository on the same origin (no CORS setup needed).

    python3 proxy.py                         # GraphDB at http://localhost:7200, port 8765
    python3 proxy.py --graphdb http://graphdb.internal:7200 --port 8800
    GRAPHDB_URL=http://localhost:7200 python3 proxy.py

Then open http://localhost:8765/ . Standard library only (Python 3.8+).
"""
import argparse, os, sys, urllib.request, urllib.error
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

HOP = {"connection", "keep-alive", "proxy-authenticate", "proxy-authorization", "te", "trailers", "transfer-encoding", "upgrade", "host", "content-length", "accept-encoding"}


class Handler(SimpleHTTPRequestHandler):
    graphdb = "http://localhost:7200"

    def _proxy(self):
        target = self.graphdb.rstrip("/") + self.path[len("/graphdb"):]
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else None
        req = urllib.request.Request(target, data=body, method=self.command)
        for k, v in self.headers.items():
            if k.lower() not in HOP:
                req.add_header(k, v)
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                status, headers, data = r.status, r.headers, r.read()
        except urllib.error.HTTPError as e:
            status, headers, data = e.code, e.headers, e.read()
        except Exception as e:  # GraphDB down or unreachable
            status, headers, data = 502, {}, ("GraphDB not reachable at %s: %s" % (self.graphdb, e)).encode()
        self.send_response(status)
        for k, v in (headers.items() if hasattr(headers, "items") else []):
            if k.lower() not in HOP:
                self.send_header(k, v)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def _route(self, fallback):
        if self.path.startswith("/graphdb/"):
            return self._proxy()
        return fallback()

    def do_GET(self):
        self._route(super().do_GET)

    def do_HEAD(self):
        self._route(super().do_HEAD)

    def do_POST(self):
        self._route(lambda: self.send_error(405))

    def do_PUT(self):
        self._route(lambda: self.send_error(405))

    def do_DELETE(self):
        self._route(lambda: self.send_error(405))

    def end_headers(self):
        if not self.path.startswith("/graphdb/"):
            self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):
        if "/graphdb/" in (args[0] if args else ""):
            sys.stderr.write("graphdb  %s\n" % (fmt % args))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--graphdb", default=os.environ.get("GRAPHDB_URL", "http://localhost:7200"))
    ap.add_argument("--port", type=int, default=int(os.environ.get("PORT", 8765)))
    a = ap.parse_args()
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    Handler.graphdb = a.graphdb
    print("RE Workbench  http://localhost:%d/   (GraphDB: %s, repository set in the workbench, default 'reg')" % (a.port, a.graphdb))
    ThreadingHTTPServer(("127.0.0.1", a.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
