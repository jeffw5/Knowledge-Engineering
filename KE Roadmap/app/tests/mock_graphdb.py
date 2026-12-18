"""A stand-in for GraphDB's RDF4J REST API, backed by rdflib, for tests (not shipped to users' runtime paths).

Supports: GET /repositories/{repo}/size, POST /repositories/{repo} (SPARQL select, form-encoded),
PUT/POST/GET/DELETE /repositories/{repo}/rdf-graphs/service?graph=…
"""
import json
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import rdflib


class MockGraphDB:
    def __init__(self, port=0):
        self.ds = rdflib.Dataset()
        self.lock = threading.Lock()
        ds, lock = self.ds, self.lock

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _send(self, code, body=b"", ctype="text/plain"):
                self.send_response(code)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def _graph(self):
                q = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(self.path).query))
                return rdflib.URIRef(q["graph"])

            def do_GET(self):
                u = urllib.parse.urlparse(self.path)
                with lock:
                    if u.path.endswith("/size"):
                        return self._send(200, str(len(ds)).encode())
                    if "/rdf-graphs/service" in u.path:
                        g = ds.graph(self._graph())
                        return self._send(200, g.serialize(format="nt").encode(), "application/n-triples")
                self._send(404)

            def do_PUT(self):
                n = int(self.headers.get("Content-Length") or 0)
                data = self.rfile.read(n).decode()
                with lock:
                    gid = self._graph()
                    ds.remove_graph(ds.graph(gid))
                    g = ds.graph(gid)
                    g.parse(data=data, format="turtle")
                self._send(204)

            def do_DELETE(self):
                with lock:
                    ds.remove_graph(ds.graph(self._graph()))
                self._send(204)

            def do_POST(self):
                u = urllib.parse.urlparse(self.path)
                n = int(self.headers.get("Content-Length") or 0)
                raw = self.rfile.read(n).decode()
                with lock:
                    if "/rdf-graphs/service" in u.path:
                        ds.graph(self._graph()).parse(data=raw, format="turtle")
                        return self._send(204)
                    q = dict(urllib.parse.parse_qsl(raw))["query"]
                    res = ds.query(q)
                    out = {"head": {"vars": [str(v) for v in res.vars]}, "results": {"bindings": []}}
                    for row in res:
                        b = {}
                        for v in res.vars:
                            val = row[v]
                            if val is not None:
                                b[str(v)] = {"type": "uri" if isinstance(val, rdflib.URIRef) else "literal", "value": str(val)}
                        out["results"]["bindings"].append(b)
                self._send(200, json.dumps(out).encode(), "application/sparql-results+json")

        self.srv = ThreadingHTTPServer(("127.0.0.1", port), H)
        self.port = self.srv.server_address[1]
        self.url = f"http://127.0.0.1:{self.port}"
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def stop(self):
        self.srv.shutdown()


if __name__ == "__main__":
    import sys
    m = MockGraphDB(int(sys.argv[1]) if len(sys.argv) > 1 else 7299)
    print("mock GraphDB on", m.url)
    threading.Event().wait()
