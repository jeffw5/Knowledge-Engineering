"""A small Turtle reader: enough for the KE knowledge-graph files (prefixes, `a`, predicate and object
lists, literals with language tags and datatypes, numbers, booleans, collections are not needed,
nested blank nodes). Returns plain (subject, predicate, object) triples.

Objects are ('iri', str) or ('lit', value, lang, datatype). Subjects and predicates are IRI strings;
blank nodes are '_:bN'.
"""
from __future__ import annotations

import re

RDF_TYPE = "http://www.w3.org/1999/02/22-rdf-syntax-ns#type"
_TOKEN = re.compile(r"""
    (?P<ws>\s+|\#[^\n]*)
  | (?P<long>\"\"\"(?:[^"\\]|\\.|"(?!""))*\"\"\")
  | (?P<str>"(?:[^"\\\n]|\\.)*")
  | (?P<iri><[^>\s]*>)
  | (?P<lang>@[a-zA-Z]+(?:-[a-zA-Z0-9]+)*)
  | (?P<dt>\^\^)
  | (?P<punct>[;,.\[\]()])
  | (?P<num>[+-]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][+-]?\d+)?(?=[\s;,.\])]))
  | (?P<name>(?:[A-Za-z_][\w.-]*)?:[\w.%-]*[\w%-]|(?:[A-Za-z_][\w.-]*)?:|[A-Za-z_]\w*|_:[\w.-]+)
""", re.X)
_ESC = {"t": "\t", "n": "\n", "r": "\r", '"': '"', "'": "'", "\\": "\\", "b": "\b", "f": "\f"}


class TurtleError(ValueError):
    pass


def _unescape(s: str) -> str:
    def rep(m):
        c = m.group(1)
        if c[0] in "uU":
            return chr(int(c[1:], 16))
        return _ESC.get(c, c)
    return re.sub(r"\\(u[0-9A-Fa-f]{4}|U[0-9A-Fa-f]{8}|.)", rep, s)


def _tokens(text: str):
    pos = 0
    while pos < len(text):
        m = _TOKEN.match(text, pos)
        if not m:
            raise TurtleError(f"cannot read Turtle near: {text[pos:pos + 60]!r}")
        pos = m.end()
        kind = m.lastgroup
        if kind == "ws":
            continue
        yield kind, m.group(kind)


def parse(text: str, prefixes: dict | None = None) -> list[tuple]:
    toks = list(_tokens(text))
    pre = dict(prefixes or {})
    triples: list[tuple] = []
    i = 0
    bn = [0]

    def peek(k=0):
        return toks[i + k] if i + k < len(toks) else (None, None)

    def take():
        nonlocal i
        t = toks[i]
        i += 1
        return t

    def iri(kind, val):
        if kind == "iri":
            return val[1:-1]
        if kind == "name":
            if val.startswith("_:"):
                return val
            if val == "a":
                return RDF_TYPE
            if ":" not in val:
                if val in ("true", "false"):
                    raise TurtleError("boolean is not an IRI")
                raise TurtleError(f"unexpected word {val!r}")
            p, local = val.split(":", 1)
            if p not in pre:
                raise TurtleError(f"unknown prefix {p!r}")
            return pre[p] + local
        raise TurtleError(f"expected an IRI, found {val!r}")

    def blank():
        bn[0] += 1
        return f"_:b{bn[0]}"

    def obj():
        kind, val = take()
        if kind in ("str", "long"):
            raw = val[3:-3] if kind == "long" else val[1:-1]
            value, lang, dt = _unescape(raw), None, None
            k2, v2 = peek()
            if k2 == "lang":
                take()
                lang = v2[1:]
            elif k2 == "dt":
                take()
                dt = iri(*take())
            return ("lit", value, lang, dt)
        if kind == "num":
            dt = "http://www.w3.org/2001/XMLSchema#" + ("integer" if re.fullmatch(r"[+-]?\d+", val) else "decimal")
            return ("lit", val, None, dt)
        if kind == "name" and val in ("true", "false"):
            return ("lit", val, None, "http://www.w3.org/2001/XMLSchema#boolean")
        if kind == "punct" and val == "[":
            node = blank()
            if peek() != ("punct", "]"):
                pred_list(node)
            if take() != ("punct", "]"):
                raise TurtleError("blank node not closed")
            return ("iri", node)
        if kind == "punct" and val == "(":
            items = []
            while peek() != ("punct", ")"):
                items.append(obj())
            take()
            return ("list", items)
        return ("iri", iri(kind, val))

    def pred_list(subj):
        while True:
            pk, pv = take()
            pred = iri(pk, pv)
            while True:
                triples.append((subj, pred, obj()))
                if peek() == ("punct", ","):
                    take()
                    continue
                break
            if peek() == ("punct", ";"):
                take()
                while peek() == ("punct", ";"):
                    take()
                if peek() in (("punct", "."), ("punct", "]")):
                    return
                continue
            return

    while i < len(toks):
        kind, val = peek()
        if kind == "name" and val in ("@prefix", "PREFIX") or (kind == "lang" and val == "@prefix"):
            take()
            p = take()[1].rstrip(":")
            pre[p] = take()[1][1:-1]
            if peek() == ("punct", "."):
                take()
            continue
        if kind == "lang" and val == "@base":
            take(); take()
            if peek() == ("punct", "."):
                take()
            continue
        if kind == "punct" and val == "[":
            take()
            subj = blank()
            if peek() != ("punct", "]"):
                pred_list(subj)
            take()
            if peek() != ("punct", "."):
                pred_list(subj)
        else:
            subj = iri(*take())
            pred_list(subj)
        if take() != ("punct", "."):
            raise TurtleError(f"expected '.' after the statements about {subj}")
    return triples


def index(triples) -> dict[str, dict[str, list]]:
    """subject → predicate → [objects]"""
    out: dict = {}
    for s, p, o in triples:
        out.setdefault(s, {}).setdefault(p, []).append(o)
    return out


def text(objs, lang="en") -> str:
    """The best literal from a list of objects: the requested language, else any."""
    lits = [o for o in objs or [] if o[0] == "lit"]
    for o in lits:
        if o[2] == lang:
            return o[1]
    return lits[0][1] if lits else ""


def iris(objs) -> list[str]:
    return [o[1] for o in objs or [] if o[0] == "iri"]


def local(iri: str) -> str:
    return re.split(r"[#/]", iri)[-1]
