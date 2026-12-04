#!/usr/bin/env python3
"""LIFELINE web interface (Section 11 bonus).

Starts a small local web server (Python standard library only) and opens the
interface in the browser:

    python ui/server.py            # http://localhost:8035
    python ui/server.py --port 9000 --no-browser

The page talks to this server through a JSON API; every answer is computed by
the engine in src/lifeline (the same functions the CLI and the tests use).
"""
import argparse
import json
import os
import sys
import threading
import time
import traceback
import webbrowser
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))

from lifeline.loader import load, default_data_path, verify_checksums  # noqa: E402
from lifeline.validation import InvalidInput  # noqa: E402
from lifeline.core.util import Deadline, Timeout  # noqa: E402
from lifeline.modules import (a_inventory as A, b_routes as B, c_windows as C, d_queue as D,  # noqa: E402
                              e_radio as E, f_network as F, g_chains as G, h_hard as H, i_nearest as I)
from lifeline import campaign as CP  # noqa: E402
from lifeline import selection as SL  # noqa: E402

CAT = {0: "Food", 1: "Water", 2: "Medicine", 3: "Tool", 4: "Rare"}
LOC = {"D": "depot", "S": "shelter", "H": "hospital", "J": "junction"}
HARD_LIMIT_S = 20          # deadline for each exact solver of module H
MAX_POINTS = 400           # sites drawn on the map
LOCK = threading.Lock()    # the dataset's case cache is not thread-safe
STATE = {}


class UserError(Exception):
    """A problem the user can fix (unknown case, bad module letter)."""


# ------------------------------------------------------------------ helpers

def _case(cid):
    cid = (cid or "").strip()
    if not cid:
        raise UserError("Choose a case first (for example 1-40).")
    ds = STATE["ds"]
    if cid not in STATE["ids"]:
        raise UserError("Case '%s' does not exist in %s. Case ids look like 1-40 or 43R-07."
                        % (cid, STATE["version"] or "the dataset"))
    return ds.case(cid)


def _limit(seq, k):
    seq = list(seq)
    return {"items": seq[:k], "total": len(seq)}


def _hard(fn):
    """Run an exact solver of module H under a deadline; DNF instead of waiting forever."""
    t = time.perf_counter()
    try:
        r = fn(Deadline(HARD_LIMIT_S))
        return {"ok": True, "result": r, "seconds": round(time.perf_counter() - t, 4)}
    except Timeout:
        return {"ok": False, "dnf": True, "seconds": HARD_LIMIT_S}


def _timed(fn):
    t = time.perf_counter()
    r = fn()
    return r, round(time.perf_counter() - t, 5)


# ------------------------------------------------------------------ API

def api_info(q):
    ds = STATE["ds"]
    chk = STATE["checksums"]
    tiers = {t: len(ds.case_ids(t)) for t in "SMLX"}
    picks = STATE["picks"]
    return {
        "version": STATE["version"], "checksum": ds.checksum,
        "checksums_ok": None if chk is None else sum(1 for _, ok in chk if ok),
        "checksums_total": None if chk is None else len(chk),
        "cases": len(STATE["ids"]), "tiers": tiers, "case_ids": STATE["ids"],
        "seed": SL.GROUP_SEED,
        "groups": {
            "Trap cases": [picks["trap46"], picks["trap47"], picks["trap48"], picks["trap49"]],
            "Campaign cases": picks["campaign"],
            "Sample outputs": picks["module_samples"],
        },
        "trap_names": {picks["trap46"]: "dock-order trap", picks["trap47"]: "best-looking-crate trap",
                       picks["trap48"]: "shortest-looks-cheapest trap", picks["trap49"]: "radio-log trap"},
    }


def api_case(q):
    c = _case(q.get("id"))
    return {
        "id": c.case_id, "group": c.group_no, "orig": c.orig_case_id, "tier": c.tier, "scenario": c.scenario,
        "V": c.V, "E": len(c.roads), "crates": len(c.crates), "capacity": c.capacity, "windows": len(c.windows),
        "alarms": len(c.alarms), "log": len(c.log), "patterns": len(c.patterns), "sites": len(c.sites),
        "dims": max(0, len(c.dims) - 1), "drum": len(c.drum_prices), "switches": c.safety_vars,
        "rules": len(c.safety_rules), "rations": len(c.rations), "sensor_nodes": c.sensor_nodes,
        "sensor_edges": len(c.sensor_edges), "waves": len(c.waves), "targets": c.targets,
        "has_claims": bool(c.claims),
    }


def mod_A(c):
    (dp, t1) = _timed(lambda: A.load_truck(c.crates, c.capacity, None, "dp"))
    (gr, t2) = _timed(lambda: A.load_truck(c.crates, c.capacity, None, "greedy"))
    by = {x.id: x for x in c.crates}
    rows = lambda ids: [{"id": i, "cat": CAT.get(by[i].cat, by[i].cat), "weight": by[i].weight, "value": by[i].value}
                        for i in ids]
    out = {"capacity": c.capacity, "crates": len(c.crates),
           "dp": {"value": dp.value, "weight": dp.weight, "chosen": rows(dp.chosen[:60]), "count": len(dp.chosen), "seconds": t1},
           "greedy": {"value": gr.value, "weight": gr.weight, "chosen": rows(gr.chosen[:60]), "count": len(gr.chosen), "seconds": t2},
           "ratio": round(gr.value / dp.value, 4) if dp.value else 1.0}
    if c.claims:
        out["claim"] = {"stored": c.claims["cargo_opt"], "match": c.claims["cargo_opt"] == dp.value}
    return out


def mod_B(c):
    targets = []
    for t in c.targets:
        rr, sec = _timed(lambda: B.plan_route(c.V, c.roads, c.penalty, 0, t))
        targets.append({"target": t, "ok": rr.ok, "cost": rr.cost, "path": rr.path, "bfs_cost": rr.bfs_cost,
                        "bfs_path": rr.bfs_path, "seconds": sec,
                        "type": LOC.get(c.loc_type[t], c.loc_type[t]) if t < len(c.loc_type) else None})
    closed = c.all_wave_roads()
    rr = B.plan_route(c.V, c.roads, c.penalty, 0, c.targets[0], closed=closed)
    return {"V": c.V, "E": len(c.roads), "targets": targets, "reachable_open": len(B.plan_route(c.V, c.roads, c.penalty, 0, 0).reachable),
            "flood": {"closed": len(set(closed)), "reachable": len(rr.reachable), "target": c.targets[0],
                      "ok": rr.ok, "cost": rr.cost}}


def mod_C(c):
    (cnt, t1) = _timed(lambda: C.earliest_finish(c.windows))
    (val, t2) = _timed(lambda: C.weighted_dp(c.windows))
    (gv, t3) = _timed(lambda: C.greedy_value(c.windows))
    by = {w.id: w for w in c.windows}
    lane = lambda ids: [{"id": i, "start": by[i].start, "finish": by[i].finish, "value": by[i].value} for i in ids]
    out = {"windows": len(c.windows),
           "span": [min((w.start for w in c.windows), default=0), max((w.finish for w in c.windows), default=1)],
           "count": {"count": cnt.count, "value": cnt.value, "lane": lane(cnt.chosen), "seconds": t1},
           "dp": {"count": val.count, "value": val.value, "lane": lane(val.chosen), "seconds": t2},
           "greedy": {"count": gv.count, "value": gv.value, "lane": lane(gv.chosen), "seconds": t3}}
    if c.claims:
        out["claim"] = {"count": c.claims["window_count_opt"], "value": c.claims["window_value_opt"],
                        "match": (c.claims["window_count_opt"], c.claims["window_value_opt"]) == (cnt.count, val.value)}
    return out


def mod_D(c):
    (q, t1) = _timed(lambda: D.run_heap(c.alarms))
    (qs, t2) = _timed(lambda: D.run_scan(c.alarms))
    s = q.summary(c.alarms)
    pr = {a.id: a.priority for a in c.alarms}
    arr = {a.id: a.tick for a in c.alarms}
    # backlog after each tick: alarms that have arrived but are not yet released
    last = q.releases[-1][0] if q.releases else 0
    arrivals = sorted(a.tick for a in c.alarms)
    rel_ticks = [t for t, _ in q.releases]
    step = max(1, (last + 1) // 300)
    backlog, ai, ri = [], 0, 0
    for t in range(0, last + 1):
        while ai < len(arrivals) and arrivals[ai] <= t:
            ai += 1
        while ri < len(rel_ticks) and rel_ticks[ri] <= t:
            ri += 1
        if t % step == 0 or t == last:
            backlog.append([t, ai - ri])
    first = [{"tick": t, "alarm": i, "priority": pr[i], "arrived": arr[i], "wait": t - arr[i]} for t, i in q.releases[:40]]
    return {"alarms": len(c.alarms), "summary": s, "first": first, "backlog": backlog,
            "same_order": q.releases == qs.releases, "seconds_heap": t1, "seconds_scan": t2}


def mod_E(c):
    pats = []
    for no, p, cnt in c.patterns:
        pos, sec = _timed(lambda: E.kmp_search(c.log, p))
        pats.append({"no": no, "pattern": p if len(p) <= 60 else p[:57] + "...", "length": len(p), "found": len(pos),
                     "stored": cnt, "match": len(pos) == cnt, "positions": pos[:12], "seconds": sec})
    out = {"log_length": len(c.log), "log_preview": c.log[:300], "patterns": pats}
    if c.report_a or c.report_b:
        (d, sc), sec = _timed(lambda: E.edit_distance(c.report_a, c.report_b))
        ops = {"R": 0, "D": 0, "I": 0}
        for o, i, j in sc:
            if o in ops:
                ops[o] += 1
        out["edit"] = {"distance": d, "bound": c.edit_bound, "ok": d <= c.edit_bound, "ops": ops,
                       "a": c.report_a[:200], "b": c.report_b[:200], "len_a": len(c.report_a), "len_b": len(c.report_b),
                       "script": " ".join("%s%d" % (o, i) for o, i, j in sc if o != "M")[:600], "seconds": sec}
    if c.log:
        (code, bits), sec = _timed(lambda: E.huffman(c.log))
        freq = {}
        for ch in c.log:
            freq[ch] = freq.get(ch, 0) + 1
        table = sorted(({"symbol": s, "count": freq[s], "code": code[s]} for s in code), key=lambda r: (-r["count"], r["symbol"]))
        out["huffman"] = {"bits": bits, "fixed": 6 * len(c.log), "symbols": len(code), "table": table[:20], "seconds": sec}
    return out


def mod_F(c):
    (k, t1) = _timed(lambda: F.kruskal(c.V, c.roads, c.penalty))
    (p, t2) = _timed(lambda: F.prim_heap(c.V, c.roads, c.penalty))
    k2 = F.kruskal(c.V, c.roads, c.penalty, closed=c.all_wave_roads())
    return {"V": c.V, "E": len(c.roads), "kruskal": {"roads": len(k.roads), "cost": k.cost, "covered": k.covered, "seconds": t1},
            "prim": {"cost": p.cost, "seconds": t2}, "flood": {"roads": len(k2.roads), "cost": k2.cost, "covered": k2.covered},
            "all_roads_cable": sum(r.cable for r in c.roads)}


def mod_G(c):
    out = {}
    if len(c.dims) >= 2:
        (cost, expr), t1 = _timed(lambda: G.matrix_chain_dp(c.dims))
        l2r, _ = G.left_to_right(c.dims)
        out["chain"] = {"matrices": len(c.dims) - 1, "dims": c.dims[:40], "optimum": cost, "left_to_right": l2r,
                        "factor": round(l2r / cost, 3) if cost else 1.0,
                        "bracketing": expr if len(expr) < 400 else expr[:400] + "...", "seconds": t1}
    if c.drum_prices:
        (best, pieces), t2 = _timed(lambda: G.drum_dp(c.drum_prices))
        gb, gpieces = G.drum_greedy(c.drum_prices)
        out["drum"] = {"length": len(c.drum_prices), "prices": c.drum_prices[:40], "best": best, "pieces": pieces[:40],
                       "greedy": gb, "greedy_pieces": list(gpieces)[:40], "seconds": t2}
        if c.claims:
            out["drum"]["claim"] = {"stored": c.claims["drum_opt"], "match": c.claims["drum_opt"] == best}
    return out


def _sample_points(points, extra=()):
    keep = set(range(0, len(points), max(1, len(points) // MAX_POINTS))) | set(extra)
    return [[i, points[i][0], points[i][1]] for i in sorted(keep)]


def mod_H(c):
    out = {}
    s = _hard(lambda dl: H.dpll(c.safety_vars, c.safety_rules, None, dl))
    out["sat"] = {"switches": c.safety_vars, "rules": len(c.safety_rules), "seconds": s["seconds"],
                  "status": "dnf" if not s["ok"] else ("sat" if s["result"] else "unsat")}
    if s["ok"] and s["result"]:
        on = [v for v in sorted(s["result"]) if s["result"][v]]
        out["sat"]["on"] = _limit(on, 40)
        out["sat"]["verified"] = H.verify_assignment(c.safety_rules, s["result"])
    r = _hard(lambda dl: H.subset_sum_dp(c.rations, c.rations_target, None, dl))
    out["rations"] = {"items": len(c.rations), "target": c.rations_target, "seconds": r["seconds"],
                      "status": "dnf" if not r["ok"] else ("found" if r["result"] is not None else "none")}
    if r["ok"] and r["result"] is not None:
        out["rations"]["chosen"] = _limit([{"item": i, "value": c.rations[i]} for i in r["result"]], 40)
        out["rations"]["sum"] = sum(c.rations[i] for i in r["result"])
    t = _hard(lambda dl: H.solve_tour(c.sites, None, dl))
    out["tour"] = {"sites": len(c.sites), "planted": c.tour_length, "seconds": t["seconds"],
                   "status": "dnf" if not t["ok"] else "ok"}
    if t["ok"] and c.sites:
        L, order, how = t["result"]
        out["tour"].update({"length": L, "method": how, "order": order if len(order) <= 2000 else order[:2000],
                            "points": [[i, x, y] for i, (x, y) in enumerate(c.sites)] if len(c.sites) <= 2000 else
                            _sample_points(c.sites)})
    cv = _hard(lambda dl: H.cover_bounded(c.sensor_nodes, c.sensor_edges, c.sensor_k, None, dl))
    apx = H.cover_2approx(c.sensor_nodes, c.sensor_edges)
    out["cover"] = {"nodes": c.sensor_nodes, "edges": len(c.sensor_edges), "k": c.sensor_k, "seconds": cv["seconds"],
                    "approx": len(apx), "status": "dnf" if not cv["ok"] else ("found" if cv["result"] is not None else "none")}
    if cv["ok"] and cv["result"] is not None:
        out["cover"]["size"] = len(cv["result"])
        out["cover"]["chosen"] = _limit(sorted(cv["result"]), 60)
        out["cover"]["verified"] = H.is_cover(c.sensor_edges, cv["result"])
    out["limit_s"] = HARD_LIMIT_S
    return out


def mod_I(c):
    out = {}
    if len(c.sites) >= 2:
        (d2, i, j), t1 = _timed(lambda: I.closest_pair_dc(c.sites))
        out["closest"] = {"i": i, "j": j, "pi": c.sites[i], "pj": c.sites[j], "d2": d2, "sites": len(c.sites),
                          "points": _sample_points(c.sites, (i, j)), "seconds": t1}
    x, y = I.serial_numbers(c.crates)
    if x and y:
        p, t2 = _timed(lambda: I.karatsuba(x, y))
        out["product"] = {"x_digits": len(x), "y_digits": len(y), "digits": len(p), "head": p[:40], "tail": p[-40:],
                          "x_head": x[:30], "y_head": y[:30], "seconds": t2,
                          "check": p == str(int(x) * int(y)) if len(x) + len(y) < 8000 else None}
    return out


MODULES = {"A": mod_A, "B": mod_B, "C": mod_C, "D": mod_D, "E": mod_E, "F": mod_F, "G": mod_G, "H": mod_H, "I": mod_I}


def api_module(q):
    m = (q.get("m") or "").upper()
    if m not in MODULES:
        raise UserError("Unknown module '%s'. Choose one of A to I." % m)
    c = _case(q.get("id"))
    t = time.perf_counter()
    out = MODULES[m](c)
    out["total_seconds"] = round(time.perf_counter() - t, 3)
    out["case"] = c.case_id
    return out


def api_campaign(q):
    c = _case(q.get("id"))
    t = time.perf_counter()
    days = CP.run_campaign(c)
    rows = []
    for d in days:
        qsum = d["queue_summary"]
        rows.append({
            "day": d["day"], "event": d["event"], "dest": d["dest"], "closed": len(d["closed"]),
            "reachable": d["reachable_count"], "trip": d["trip"],
            "route_cost": d["route_cost"], "bfs_cost": d["bfs_cost"],
            "route": d["route"][:30] if d["route"] else None, "route_len": len(d["route"]) - 1 if d["route"] else None,
            "cable_cost": d["cable"].cost, "cable_roads": len(d["cable"].roads), "cable_prim": d["cable_baseline_cost"],
            "load_dp": d["load"].value if d["load"] else None, "load_greedy": d["load_baseline"].value if d["load"] else None,
            "load_weight": d["load"].weight if d["load"] else None,
            "load_cats": {CAT[k]: v for k, v in d.get("load_cats", {}).items()}, "load_skipped": d.get("load_skipped"),
            "win_available": d["windows_available"], "win_count": d["win_count"].count,
            "win_dp": d["win_value"].value, "win_greedy": d["win_baseline"].value,
            "alarms": d["alarms"], "mean_wait": round(qsum["mean_wait"], 2), "max_wait": qsum["max_wait"],
            "max_backlog": qsum["max_backlog"],
            "checks": [{"name": k, "ok": bool(v)} for k, v in d["checks"].items()],
        })
    return {"case": c.case_id, "tier": c.tier, "V": c.V, "capacity": c.capacity, "days": rows,
            "notes": CP.difficult_notes(c, days),
            "checks_passed": sum(sum(1 for k in r["checks"] if k["ok"]) for r in rows),
            "checks_total": sum(len(r["checks"]) for r in rows),
            "seconds": round(time.perf_counter() - t, 3)}


ROUTES = {"/api/info": api_info, "/api/case": api_case, "/api/module": api_module, "/api/campaign": api_campaign}


# ------------------------------------------------------------------ HTTP

class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):  # keep the console readable
        pass

    def _send(self, code, body, ctype):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path in ("/", "/index.html"):
            with open(os.path.join(HERE, "index.html"), "rb") as f:
                return self._send(200, f.read(), "text/html; charset=utf-8")
        fn = ROUTES.get(url.path)
        if fn is None:
            return self._send(404, json.dumps({"error": "Not found"}), "application/json")
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        try:
            with LOCK:
                res = fn(q)
            return self._send(200, json.dumps(res), "application/json")
        except UserError as e:
            return self._send(400, json.dumps({"error": str(e)}), "application/json")
        except InvalidInput as e:
            return self._send(422, json.dumps({"error": "Invalid input in this case: %s" % e}), "application/json")
        except Exception as e:  # report, never crash the server
            traceback.print_exc()
            return self._send(500, json.dumps({"error": "Internal error: %r" % e}), "application/json")


def main(argv=None):
    ap = argparse.ArgumentParser(description="LIFELINE web interface")
    ap.add_argument("--data", default=default_data_path(ROOT))
    ap.add_argument("--port", type=int, default=8035)
    ap.add_argument("--no-browser", action="store_true")
    args = ap.parse_args(argv)
    print("Loading dataset from %s ..." % os.path.relpath(args.data, ROOT), flush=True)
    t = time.perf_counter()
    ds = load(args.data, cache_dir=os.path.join(ROOT, ".cache"))
    STATE.update(ds=ds, ids=ds.case_ids(), version=ds.version, checksums=verify_checksums(ds.source), picks=SL.picks(ds))
    print("Loaded %d cases (%s) in %.1f s" % (len(STATE["ids"]), ds.version or "group workbook", time.perf_counter() - t))
    srv = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    url = "http://localhost:%d" % args.port
    print("LIFELINE interface running at %s  (press Ctrl+C to stop)" % url, flush=True)
    if not args.no_browser:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")
    return 0


if __name__ == "__main__":
    sys.exit(main())
