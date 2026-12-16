#!/usr/bin/env python3
"""
serve.py — run the Knowledge-Engineering repository locally, as one site.

The repository is laid out exactly like the website (ke.enablingvalue.com), and every page links to the
others by relative paths. This server serves the repository at http://localhost:3000/ with that same
layout, and adds what a static site can't do:

    /graphdb/*          forwarded to GraphDB (GRAPHDB_URL), for the KE Workbench and RE Workbench tools
    /api/ingest/*       the KE Workbench ingestion endpoints (KE Workbench/ingest/ingest_api.py)
    /architecture/*     the Requirements Engineering Architecture editions in KE Requirements (RE Workbench)
    /KE Semantic Services/api/*   forwarded to the KE Semantic Services app server (SSA_URL, default :3001)

Static pages also work opened straight from disk and on the website; the server is needed only for the
tools that read GraphDB, ingestion, and the RE Workbench's PDF renderer.

Environment (all optional):
    KE_ROOT       the repository folder to serve   (default: the folder this file is in)
    GRAPHDB_URL   GraphDB                          (default: http://127.0.0.1:7200)
    PORT          port                             (default: 3000)
    HOST          address to listen on             (default: localhost; 0.0.0.0 shares it on your network)
    OPEN=1        open the browser on start

    python3 serve.py            then open http://localhost:3000/
"""
import importlib, importlib.util, json, os, socket, sys, threading, urllib.error, urllib.parse, urllib.request, webbrowser
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

ROOT = os.path.abspath(os.environ.get('KE_ROOT') or os.path.dirname(os.path.abspath(__file__)))
GRAPHDB_URL = os.environ.get('GRAPHDB_URL', 'http://127.0.0.1:7200').rstrip('/')
PORT = int(os.environ.get('PORT', '3000'))
HOST = os.environ.get('HOST', 'localhost')

WORKBENCH = os.path.join(ROOT, 'KE Workbench')
# the KE Semantic Services (Virtual Team) workbench has its own app server; its pages, opened from this server,
# call api/… relative to their folder, which is forwarded there
SSA_URL = os.environ.get('SSA_URL', 'http://127.0.0.1:3001').rstrip('/')
SSA_API = ('/KE%20Semantic%20Services/api/', '/KE Semantic Services/api/')
RE_WORKBENCH = os.path.join(ROOT, 'KE Requirements', 'RE Workbench')
ARCHITECTURE = os.path.join(ROOT, 'KE Requirements')     # "Requirements Engineering Architecture v<N>.pdf"


def _load(name, path):
    """Import a module from a file, or None if it can't be loaded."""
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    except Exception as e:
        print(f'  (could not load {path}: {e})')
        return None


RE_PROXY = _load('re_proxy', os.path.join(RE_WORKBENCH, 'proxy.py'))   # architecture_editions, ARCH_NAME


class Handler(SimpleHTTPRequestHandler):

    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    # ── routing ─────────────────────────────────────────────────────────
    def _route(self, method):
        p = self.path
        if p.startswith('/graphdb/'):
            return self._graphdb(method)
        for pre in SSA_API:
            if p.startswith(pre):
                return self._forward(method, SSA_URL + '/api/' + p[len(pre):], 'KE Semantic Services (start.command starts it on :3001)')
        i = p.find('/api/ingest/')                    # absolute, or relative to the KE Workbench (guide-sync)
        if i >= 0:
            self.path = p[i:]
            return self._ingest(method)
        if p.startswith('/architecture/') and method in ('GET', 'HEAD'):
            return self._architecture()
        if method == 'GET':
            return super().do_GET()
        if method == 'HEAD':
            return super().do_HEAD()
        self.send_error(405)

    def do_GET(self): self._route('GET')
    def do_HEAD(self): self._route('HEAD')
    def do_POST(self): self._route('POST')
    def do_PUT(self): self._route('PUT')
    def do_DELETE(self): self._route('DELETE')

    def do_OPTIONS(self):
        self.send_response(200); self._cors(); self.end_headers()

    def end_headers(self):
        # pages must never come from the browser cache, or an updated page keeps showing its old version
        if not self.path.startswith('/graphdb/'):
            self.send_header('Cache-Control', 'no-store, must-revalidate')
            self.send_header('Expires', '0')
        super().end_headers()

    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET,POST,PUT,DELETE,OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type,Accept,Authorization,X-GraphDB-Repository,X-Requested-With')

    def _send(self, status, ctype, data, extra=None):
        self.send_response(status)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(data)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(data)

    # ── /graphdb/* → GraphDB ────────────────────────────────────────────
    def _graphdb(self, method):
        target = GRAPHDB_URL + self.path[len('/graphdb'):]
        n = int(self.headers.get('Content-Length', 0) or 0)
        body = self.rfile.read(n) if n else None
        req = urllib.request.Request(target, data=body, method=method)
        for k, v in self.headers.items():
            if k.lower() not in ('host', 'connection', 'keep-alive', 'transfer-encoding'):
                req.add_header(k, v)
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                status, headers, data = r.status, r.headers, (b'' if method == 'HEAD' else r.read())
                ctype = r.headers.get('Content-Type', '')
                if data and ('json' in ctype or 'text' in ctype):
                    # GraphDB's own addresses in a response point back through this server
                    base = f"http://{self.headers.get('Host', f'localhost:{PORT}')}/graphdb".encode()
                    data = data.replace(b'http://127.0.0.1:7200', base).replace(b'http://localhost:7200', base)
        except urllib.error.HTTPError as e:
            status, headers, data = e.code, e.headers, (b'' if method == 'HEAD' else e.read())
        except Exception as e:
            status, headers, data = 502, {}, f'GraphDB not reachable at {GRAPHDB_URL}: {e}'.encode()
        self.send_response(status)
        self._cors()
        for k, v in (headers.items() if hasattr(headers, 'items') else []):
            if k.lower() not in ('transfer-encoding', 'connection', 'access-control-allow-origin', 'content-length'):
                self.send_header(k, v)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        if method != 'HEAD':
            self.wfile.write(data)

    # ── KE Semantic Services/api/* → its app server ─────────────────────
    def _forward(self, method, target, what):
        n = int(self.headers.get('Content-Length', 0) or 0)
        body = self.rfile.read(n) if n else None
        req = urllib.request.Request(target, data=body, method=method)
        for k, v in self.headers.items():
            if k.lower() not in ('host', 'connection', 'keep-alive', 'transfer-encoding'):
                req.add_header(k, v)
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                status, headers, data = r.status, r.headers, (b'' if method == 'HEAD' else r.read())
        except urllib.error.HTTPError as e:
            status, headers, data = e.code, e.headers, (b'' if method == 'HEAD' else e.read())
        except Exception as e:
            status, headers, data = 502, {}, f'{what} not reachable: {e}'.encode()
        self.send_response(status)
        for k, v in (headers.items() if hasattr(headers, 'items') else []):
            if k.lower() not in ('transfer-encoding', 'connection', 'content-length'):
                self.send_header(k, v)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        if method != 'HEAD':
            self.wfile.write(data)

    # ── /api/ingest/* → KE Workbench/ingest/ingest_api.py ───────────────
    _ingest_stamp = None

    def _ingest(self, method):
        here = os.path.join(WORKBENCH, 'ingest')
        try:
            if here not in sys.path:
                sys.path.insert(0, here)
            api = importlib.import_module('ingest_api')
            # pick up updated ingestion code without a restart
            stamp = tuple(os.path.getmtime(os.path.join(here, f)) for f in ('ke_ingest.py', 'ingest_api.py'))
            if Handler._ingest_stamp not in (None, stamp):
                importlib.reload(importlib.import_module('ke_ingest'))
                api = importlib.reload(api)
                print('  ingest: reloaded updated ingestion code')
            Handler._ingest_stamp = stamp
        except Exception as e:
            msg = json.dumps({'ok': False, 'error': f'Ingestion module failed to load: {e}'}).encode()
            return self._send(500, 'application/json', msg)
        api.handle(self, method, GRAPHDB_URL)

    # ── /architecture/* → the editions in KE Requirements ───────────────
    def _architecture(self):
        if not RE_PROXY:
            return self._send(404, 'text/plain', b'RE Workbench proxy.py not found')
        rel = urllib.parse.unquote(self.path.split('?', 1)[0][len('/architecture/'):])
        if rel in ('', 'index.json'):
            body = {'folder': 'KE Requirements', 'editions': RE_PROXY.architecture_editions(ARCHITECTURE)}
            return self._send(200, 'application/json', json.dumps(body, indent=1).encode())
        if '/' in rel or '\\' in rel or not RE_PROXY.ARCH_NAME.match(rel):
            return self._send(404, 'text/plain', b'Not an architecture document')
        path = os.path.join(ARCHITECTURE, rel)
        if not os.path.isfile(path):
            return self._send(404, 'text/plain', b'Not found')
        with open(path, 'rb') as f:
            data = f.read()
        pdf = rel.lower().endswith('.pdf')
        ctype = 'application/pdf' if pdf else 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        disp = ('inline' if pdf else 'attachment') + "; filename*=UTF-8''" + urllib.parse.quote(rel)
        return self._send(200, ctype, data, {'Content-Disposition': disp})

    def log_message(self, fmt, *args):
        if 'favicon' not in str(args[0] if args else ''):
            super().log_message(fmt, *args)


class V6Server(ThreadingHTTPServer):
    address_family = socket.AF_INET6


def refresh_architecture():
    """Keep the RE Workbench's from-disk copies of the architecture PDFs current (build_architecture_js.py)."""
    mod = _load('re_arch_js', os.path.join(RE_WORKBENCH, 'build_architecture_js.py'))
    if mod:
        try:
            eds = mod.build(quiet=True)
            print(f"✓ RE architecture editions for opening from disk: {', '.join('v' + e['version'] for e in eds) or 'none'}")
        except Exception as e:
            print(f'  (could not refresh the RE architecture copies: {e})')


def refresh_guide():
    """Keep KE Governance's from-disk copy of the newest Semantic Governance guide current (build_guide_js.py)."""
    mod = _load('kg_guide_js', os.path.join(ROOT, 'Semantic Governance', 'KE Governance', 'build_guide_js.py'))
    if mod:
        try:
            g = mod.build(quiet=True)
            print(f"✓ Semantic Governance guide for opening from disk: {('v' + g['edition']) if g else 'none found'}")
        except Exception as e:
            print(f'  (could not refresh the guide copy: {e})')


def main():
    refresh_architecture()
    refresh_guide()
    hosts = ['127.0.0.1', '::1'] if HOST == 'localhost' else [HOST]
    servers, errors = [], []
    for h in hosts:
        try:
            servers.append((V6Server if ':' in h else ThreadingHTTPServer)((h, PORT), Handler))
        except OSError as e:
            errors.append((h, e))
    if not servers or any(e.errno in (48, 98) for _, e in errors):
        for s in servers:
            s.server_close()
        print(f'✗ Port {PORT} is in use — probably an older server. Stop it with:  lsof -ti tcp:{PORT} | xargs kill')
        raise SystemExit(1)
    print(f'✓ Knowledge-Engineering at http://localhost:{PORT}/   (serving {ROOT})')
    print(f'  SAE Dashboard   http://localhost:{PORT}/Semantic%20Ecosystem/SAE%20Dashboard.html')
    print(f'  KE Workbench    http://localhost:{PORT}/KE%20Workbench/')
    print(f'  KE Governance   http://localhost:{PORT}/Semantic%20Governance/KE%20Governance.html')
    print(f'  RE Workbench    http://localhost:{PORT}/KE%20Requirements/RE%20Workbench/')
    print(f'  Semantic Services http://localhost:{PORT}/KE%20Semantic%20Services/   (its api/ → {SSA_URL})')
    print(f'✓ /graphdb/* → {GRAPHDB_URL}   ✓ /api/ingest/*   ✓ /architecture/*')
    print('  Press Ctrl+C to stop\n')
    for s in servers[1:]:
        threading.Thread(target=s.serve_forever, daemon=True).start()
    if os.environ.get('OPEN') == '1':
        threading.Timer(1.0, lambda: webbrowser.open(f'http://localhost:{PORT}/Semantic%20Ecosystem/SAE%20Dashboard.html')).start()
    try:
        servers[0].serve_forever()
    except KeyboardInterrupt:
        print('\nStopped.')


if __name__ == '__main__':
    main()
