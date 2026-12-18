"""Minimal GraphDB / RDF4J client (standard library only), as in ke_fabric/graphsync.py."""
from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request


class GraphError(RuntimeError):
    pass


class GraphDB:
    def __init__(self, url: str, repository: str, timeout: float = 15):
        self.base = url.rstrip("/") + "/repositories/" + urllib.parse.quote(repository, safe="")
        self.timeout = timeout

    def _req(self, method: str, url: str, data: bytes | None = None, ctype: str | None = None, accept: str | None = None) -> bytes:
        req = urllib.request.Request(url, data=data, method=method)
        if ctype:
            req.add_header("Content-Type", ctype)
        if accept:
            req.add_header("Accept", accept)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            raise GraphError(f"GraphDB {method} {e.code}: {e.read().decode('utf-8', 'replace')[:300]}") from None
        except (urllib.error.URLError, OSError) as e:
            raise GraphError(f"GraphDB is not reachable at {self.base} ({e})") from None

    def ping(self) -> int:
        return int(self._req("GET", self.base + "/size").decode().strip() or 0)

    def select(self, query: str) -> list[dict]:
        body = urllib.parse.urlencode({"query": query}).encode()
        raw = self._req("POST", self.base, body, "application/x-www-form-urlencoded", "application/sparql-results+json")
        res = json.loads(raw)
        return [{k: v["value"] for k, v in b.items()} for b in res["results"]["bindings"]]

    def _graph_url(self, g: str) -> str:
        return self.base + "/rdf-graphs/service?graph=" + urllib.parse.quote(g, safe="")

    def put_graph(self, g: str, turtle: str) -> None:
        self._req("PUT", self._graph_url(g), turtle.encode("utf-8"), "text/turtle;charset=UTF-8")

    def post_graph(self, g: str, turtle: str) -> None:
        self._req("POST", self._graph_url(g), turtle.encode("utf-8"), "text/turtle;charset=UTF-8")

    def delete_graph(self, g: str) -> None:
        """Drop a named graph. A graph that is already gone counts as deleted."""
        try:
            self._req("DELETE", self._graph_url(g))
        except GraphError as e:
            if " 404:" not in str(e):
                raise

    def get_graph(self, g: str) -> str:
        return self._req("GET", self._graph_url(g), accept="application/n-triples").decode("utf-8")
