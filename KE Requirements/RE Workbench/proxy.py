#!/usr/bin/env python3
"""RE Workbench local server.

Serves the workbench from this folder and forwards /graphdb/* to GraphDB, so every
tool reads and writes the REG repository on the same origin (no CORS setup needed).

    python3 proxy.py                         # GraphDB at http://localhost:7200, port 8765
    python3 proxy.py --graphdb http://graphdb.internal:7200 --port 8800
    GRAPHDB_URL=http://localhost:7200 python3 proxy.py

Then open http://localhost:8765/ . Standard library only (Python 3.8+).

It also serves the Requirements Engineering Architecture from the folder that holds it
(by default the folder above this one, KE Requirements) at /architecture/:

    /architecture/index.json   every "Requirements Engineering Architecture v<N>.pdf" found there
    /architecture/<file>       that PDF, or the .docx of the same edition

    python3 proxy.py --architecture "/path/to/KE Requirements"
"""
import argparse, datetime, json, os, re, sys, urllib.parse, urllib.request, urllib.error
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

HOP = {"connection", "keep-alive", "proxy-authenticate", "proxy-authorization", "te", "trailers", "transfer-encoding", "upgrade", "host", "content-length", "accept-encoding"}


ARCH_NAME = re.compile(r"^Requirements[ _]Engineering[ _]Architecture[ _]v(\d+(?:\.\d+)*)\.(pdf|docx)$", re.I)


def architecture_editions(folder):
    """Editions of the architecture in `folder`, newest first. Only direct children whose
    name matches ARCH_NAME are listed; the PDF is required, the .docx is optional."""
    found = {}
    try:
        names = os.listdir(folder)
    except OSError:
        return []
    for name in names:
        m = ARCH_NAME.match(name)
        path = os.path.join(folder, name)
        if not m or not os.path.isfile(path):
            continue
        ed = found.setdefault(m.group(1), {"version": m.group(1)})
        st = os.stat(path)
        if m.group(2).lower() == "pdf":
            ed.update(file="/architecture/" + urllib.parse.quote(name), name=name, bytes=st.st_size,
                      date=datetime.date.fromtimestamp(st.st_mtime).isoformat())
        else:
            ed["docx"] = "/architecture/" + urllib.parse.quote(name)
    eds = [e for e in found.values() if "file" in e]
    eds.sort(key=lambda e: [int(x) for x in e["version"].split(".")], reverse=True)
    return eds


class Handler(SimpleHTTPRequestHandler):
    graphdb = "http://localhost:7200"
    architecture = ".."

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

    def _send(self, status, ctype, data, extra=None):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def _architecture(self):
        rel = urllib.parse.unquote(self.path.split("?", 1)[0][len("/architecture/"):])
        if rel in ("", "index.json"):
            body = json.dumps({"folder": os.path.abspath(self.architecture), "editions": architecture_editions(self.architecture)}, indent=1)
            return self._send(200, "application/json", body.encode())
        # Only an architecture file directly in that folder; nothing else is reachable here.
        if "/" in rel or "\\" in rel or not ARCH_NAME.match(rel):
            return self._send(404, "text/plain", b"Not an architecture document")
        path = os.path.join(self.architecture, rel)
        if not os.path.isfile(path):
            return self._send(404, "text/plain", b"Not found")
        with open(path, "rb") as f:
            data = f.read()
        pdf = rel.lower().endswith(".pdf")
        ctype = "application/pdf" if pdf else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        disp = ("inline" if pdf else "attachment") + "; filename*=UTF-8''" + urllib.parse.quote(rel)
        return self._send(200, ctype, data, {"Content-Disposition": disp})

    def _route(self, fallback):
        if self.path.startswith("/graphdb/"):
            return self._proxy()
        if self.path.startswith("/architecture/") and self.command in ("GET", "HEAD"):
            return self._architecture()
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
    here = os.path.dirname(os.path.abspath(__file__))
    ap.add_argument("--architecture", default=os.environ.get("RE_ARCHITECTURE_DIR", os.path.dirname(here)),
                    help="folder that holds 'Requirements Engineering Architecture v<N>.pdf' (default: the folder above this one)")
    a = ap.parse_args()
    Handler.architecture = os.path.abspath(a.architecture)
    os.chdir(here)
    Handler.graphdb = a.graphdb
    print("RE Workbench  http://localhost:%d/   (GraphDB: %s, repository set in the workbench, default 'reg')" % (a.port, a.graphdb))
    eds = architecture_editions(Handler.architecture)
    print("Architecture  %s  (%s)" % (Handler.architecture, ", ".join("v" + e["version"] for e in eds) or "no editions found"))
    ThreadingHTTPServer(("127.0.0.1", a.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
