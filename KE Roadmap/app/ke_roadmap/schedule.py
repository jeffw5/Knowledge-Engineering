"""Planning and harmonization.

Weeks are counted from each program's start (week 1 starts on the start date). A deliverable is due on the Friday of
its forecast week; a gate falls on its week plus its day offset (0 = Monday, 4 = Friday).

plan(doc)        critical-path plan for programs whose deliverables carry durations (rm:durationWeeks) and
                 finish-to-start dependencies (rm:requires); planned pauses push work past them.
harmonize(...)   the portfolio view: each program's effective start from its requested start and the gates it waits
                 for (queue rule: start date + prerequisite gates), every date, cross-program slack and the conflicts.
                 It flags; it never changes a program's own dates.
"""
from __future__ import annotations

import math
from datetime import date, timedelta


def d(s) -> date | None:
    return date.fromisoformat(s) if s else None


def week_date(start: date, week: float, day: int | None = None) -> date:
    """Day 0-3: that many days into the week. Otherwise the week's last working day, as the MVP1 tracker counts it
    (start + 7 x week - 1, moved back off a weekend), which is the Friday when weeks start on a Monday."""
    if day is not None and int(day) < 4:
        return start + timedelta(days=7 * (int(week) - 1) + int(day))
    x = start + timedelta(days=7 * int(week) - 1)
    while x.weekday() >= 5:
        x -= timedelta(days=1)
    return x


def next_monday(x: date) -> date:
    return x + timedelta(days=(7 - x.weekday()) % 7 or 7)


def is_planned(doc: dict) -> bool:
    return any(isinstance(x.get("dur"), (int, float)) for x in doc.get("deliverables", []))


def _pauses(doc: dict, start: date) -> list:
    out = []
    for p in doc.get("pauses", []):
        a, b = d(p["from"]), d(p["to"])
        if a and b:
            out.append(((a - start).days / 7, ((b - start).days + 1) / 7))
    return out


def _place(s: float, dur: float, pauses: list) -> tuple[float, float]:
    for ps, pe in pauses:
        if ps <= s < pe:
            s = pe
    e = s + dur
    for ps, pe in pauses:
        if dur > 0 and s < ps < e:
            e += pe - ps
    return s, e


def _order(dels: list) -> list:
    by = {x["id"]: x for x in dels}
    seen, out = set(), []

    def visit(x, stack=()):
        if x["id"] in seen:
            return
        if x["id"] in stack:
            raise ValueError("dependency cycle through " + x["id"])
        for r in x.get("requires", []):
            if r in by:
                visit(by[r], stack + (x["id"],))
        seen.add(x["id"])
        out.append(x)
    for x in dels:
        visit(x)
    return out


def plan(doc: dict, slip_pct: float = 0, extra: dict | None = None) -> dict:
    """{id: {s, e, week}} in weeks from the program start (0-based offsets; week is the 1-based due week)."""
    start = d(doc.get("start")) or date.today()
    pauses = _pauses(doc, start)
    f = 1 + (slip_pct or 0) / 100
    out = {}
    for x in _order(doc.get("deliverables", [])):
        dur = float(x["dur"]) if isinstance(x.get("dur"), (int, float)) else 1.0
        ready = max([out[r]["e"] for r in x.get("requires", []) if r in out] or [0.0])
        s, e = _place(ready, dur * f + (extra or {}).get(x["id"], 0), pauses)
        out[x["id"]] = {"s": s, "e": e, "week": max(1, math.ceil(e - 1e-9))}
    return out


def critical(doc: dict) -> dict:
    """{id: slack weeks}; 0 means on the critical path."""
    base = plan(doc)
    if not base:
        return {}
    end = max(v["e"] for v in base.values())
    end_with = lambda i, w: max(v["e"] for v in plan(doc, extra={i: w}).values())
    out = {}
    for x in doc["deliverables"]:
        if end_with(x["id"], 30) <= end + 1e-6:
            out[x["id"]] = 30.0
            continue
        lo, hi = 0.0, 30.0
        for _ in range(9):
            mid = (lo + hi) / 2
            if end_with(x["id"], mid) <= end + 1e-6:
                lo = mid
            else:
                hi = mid
        out[x["id"]] = round(lo, 1)
    return out


def replan(doc: dict) -> bool:
    """Programs still in the queue follow their plan: baseline and forecast weeks are the planned weeks.
    Once a program is active its forecasts belong to the people updating it. Returns True if anything changed."""
    if not is_planned(doc) or doc.get("queueStatus") in ("active", "closed"):
        return False
    p, changed = plan(doc), False
    for x in doc["deliverables"]:
        w = p[x["id"]]["week"]
        if x.get("base") != w or x.get("fcst") != w:
            x["base"] = x["fcst"] = w
            changed = True
    for g in doc.get("gates", []):
        ws = [p[x["id"]]["week"] for x in doc["deliverables"] if x.get("gate") == g["id"]]
        if ws and g.get("week") != max(ws):
            g["week"], g["day"] = max(ws), 4
            changed = True
    return changed


def _parse_ref(ref: str):
    parts = (ref or "").split(":", 2)
    return (parts + [None, None])[:3]


def harmonize(programs: dict, links: list, today: date | None = None, slip_pct: float = 0) -> dict:
    today = today or date.today()
    prereq = {}
    for l in links:
        if l["kind"] == "starts-after" and l.get("status") != "rejected":
            pid = _parse_ref(l["from"])[0]
            prereq.setdefault(pid, []).append(l)
    order, seen = [], set()

    def visit(pid, stack=()):
        if pid in seen or pid not in programs:
            return
        if pid in stack:
            return
        for l in prereq.get(pid, []):
            visit(_parse_ref(l["to"])[0], stack + (pid,))
        seen.add(pid)
        order.append(pid)
    for pid in sorted(programs, key=lambda p: (programs[p].get("queuePriority", 50), programs[p].get("requestedStart") or programs[p].get("start") or "9999")):
        visit(pid)

    res, conflicts = {}, []
    for pid in order:
        doc = programs[pid]
        requested = d(doc.get("requestedStart")) or d(doc.get("start"))
        eff, held = requested, []
        for l in prereq.get(pid, []):
            opid, _, gid = _parse_ref(l["to"])
            o = res.get(opid)
            g = next((g for g in (o or {}).get("gates", []) if g["id"] == gid), None) if o else None
            if not g or not g["forecast"]:
                held.append({"link": l["id"], "gate": l["to"], "date": None})
                continue
            ready = next_monday(d(g["forecast"]))
            if eff is None or ready > eff:
                held.append({"link": l["id"], "gate": l["to"], "date": g["forecast"]})
                eff = ready
        r = {"id": pid, "label": doc["label"], "folder": doc.get("folder", ""), "queueStatus": doc.get("queueStatus", "queued"),
             "queuePriority": doc.get("queuePriority", 50), "requestedStart": doc.get("requestedStart") or doc.get("start"),
             "startConfirmed": bool(doc.get("startConfirmed")), "effectiveStart": eff.isoformat() if eff else None,
             "heldBy": held, "planned": is_planned(doc), "tracks": doc.get("tracks", []), "packages": doc.get("packages", []),
             "pauses": doc.get("pauses", []), "gates": [], "deliverables": [], "finish": None}
        res[pid] = r
        if not eff:
            conflicts.append({"type": "unscheduled", "program": pid, "text": f"{doc['label']} has no start date; it waits in the queue."})
            continue
        if held and requested and eff > requested:
            conflicts.append({"type": "held", "program": pid, "text": f"{doc['label']} asked to start {requested.isoformat()} but its prerequisite gate forecasts hold it to {eff.isoformat()}."})
        sdoc = dict(doc, start=eff.isoformat())
        pl = plan(sdoc, slip_pct) if is_planned(doc) else {}
        slack = critical(sdoc) if is_planned(doc) and len(doc["deliverables"]) <= 150 else {}
        for x in doc.get("deliverables", []):
            dur = float(x["dur"]) if isinstance(x.get("dur"), (int, float)) else 1.0
            fc = int(x.get("fcst") or x.get("base") or 1)
            if slip_pct and pl:
                fc = max(fc, pl[x["id"]]["week"])
            if x.get("status") == "done" and x.get("actual"):
                fc = int(x["actual"])
            due = week_date(eff, fc)
            st = eff + timedelta(days=round(pl[x["id"]]["s"] * 7)) if pl and not slip_pct and fc == pl[x["id"]]["week"] else due - timedelta(days=round(dur * 7) - 3)
            st = max(st, eff)
            item = {"id": x["id"], "title": x.get("title", ""), "ws": x.get("ws"), "proj": x.get("proj"), "gate": x.get("gate"),
                    "owner": x.get("owner", ""), "pct": 100 if x.get("status") == "done" else int(x.get("pct") or 0),
                    "status": x.get("status", "not-started"), "base": x.get("base"), "fcst": fc, "start": st.isoformat(), "due": due.isoformat(),
                    "baseDue": week_date(eff, int(x.get("base") or fc)).isoformat(), "slip": fc - int(x.get("base") or fc),
                    "slack": slack.get(x["id"]), "crit": slack.get(x["id"]) is not None and slack.get(x["id"], 9) < 0.05,
                    "overdue": bool(doc.get("startConfirmed")) and x.get("status") != "done" and due < today}
            r["deliverables"].append(item)
        for g in doc.get("gates", []):
            planned = week_date(eff, g["week"], g.get("day"))
            dues = [d(i["due"]) for i in r["deliverables"] if i["gate"] == g["id"]]
            fc = max([planned] + dues)
            r["gates"].append({"id": g["id"], "label": g["label"], "planned": planned.isoformat(), "forecast": fc.isoformat(),
                               "lateDays": (fc - planned).days})
            if fc > planned:
                conflicts.append({"type": "gate-slip", "program": pid, "text": f"{doc['label']} gate {g['id']} forecast {fc.isoformat()}, {(fc - planned).days} days after plan."})
        allds = [d(i["due"]) for i in r["deliverables"]] + [d(g["forecast"]) for g in r["gates"]]
        r["finish"] = max(allds).isoformat() if allds else eff.isoformat()
        over = [i for i in r["deliverables"] if i["overdue"]]
        if over:
            conflicts.append({"type": "overdue", "program": pid, "text": f"{doc['label']}: {len(over)} deliverables past their forecast."})

    def find(ref):
        pid, kind, lid = _parse_ref(ref)
        r = res.get(pid)
        if not r or not r.get("effectiveStart"):
            return pid, kind, lid, None, None
        if kind == "deliverable":
            i = next((i for i in r["deliverables"] if i["id"] == lid), None)
            return pid, kind, lid, (i or {}).get("due"), (i or {}).get("title")
        if kind == "gate":
            g = next((g for g in r["gates"] if g["id"] == lid), None)
            return pid, kind, lid, (g or {}).get("forecast"), (g or {}).get("label")
        if kind == "item":
            it = next((it for it in programs[pid].get("register", []) if it["code"] == lid), None)
            return pid, kind, lid, None, (it or {}).get("title")
        return pid, kind, lid, None, None

    out_links = []
    for l in links:
        fp, fk, fl, fdate, ftitle = find(l["from"])
        tp, tk, tl, tdate, ttitle = find(l.get("to")) if l.get("to") else (None,) * 5
        need = None
        if l.get("neededByWeek") and res.get(fp, {}).get("effectiveStart"):
            need = week_date(d(res[fp]["effectiveStart"]), l["neededByWeek"]).isoformat()
        elif fk == "deliverable" and fdate:
            need = fdate
        sl = (d(need) - d(tdate)).days if need and tdate and l["kind"] in ("satisfies", "partly-satisfies") else None
        o = dict(l, fromProgram=fp, fromId=fl, fromTitle=ftitle, toProgram=tp, toId=tl, toTitle=ttitle,
                 neededBy=need, providerDate=tdate, slackDays=sl)
        out_links.append(o)
        if sl is not None and sl < 0 and l.get("status") != "rejected":
            conflicts.append({"type": "link-late", "program": fp, "link": l["id"],
                              "text": f"{programs[fp]['label']} {fl} needs {tp} {tl} by {need}; it is forecast {tdate} ({-sl} days late)."})
    spans = [(r["effectiveStart"], r["finish"]) for r in res.values() if r.get("effectiveStart")]
    return {"today": today.isoformat(), "slip": slip_pct, "order": order, "programs": [res[p] for p in order],
            "links": out_links, "conflicts": conflicts,
            "span": {"from": min(s for s, _ in spans), "to": max(f for _, f in spans)} if spans else None}


_MON = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}


def phase_date(phase: str) -> date | None:
    """'Phase 1 · Pilot routes · G1 8 Mar 2027' → 2027-03-08 (the gate date a registry phase names, if any)."""
    import re
    m = re.search(r"(\d{1,2})\s+([A-Za-z]{3})[a-z]*\s+(\d{4})", phase or "")
    if not m or m.group(2).lower() not in _MON:
        return None
    return date(int(m.group(3)), _MON[m.group(2).lower()], int(m.group(1)))
