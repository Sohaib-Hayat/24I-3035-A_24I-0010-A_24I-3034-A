"""Seven-day campaign coordinator (Section 7.4).

Each day, starting at the HQ (location 0):
  1. apply the day's changes (minutes, penalties, crate values, extra alarms),
  2. block the day's roads (wave i = wave (i mod number of waves); waves from day 6 stay),
  3. Module B: is the destination reachable? if not, the trip is skipped;
     otherwise choose the cheapest route (Dijkstra) - baseline: fewest-roads route (BFS);
  4. Module F: cable layout over the locations reachable today (Kruskal) - baseline: Prim;
  5. Module A: load the truck with the values of the day (days 1-6, only if the trip is made)
     (DP) - baseline: value-per-kg greedy;
  6. Module C: rescue windows, excluding windows with (window_id + day) % 5 == 0
     (earliest-finish for count, weighted DP for value) - baseline: value greedy;
  7. Module D: alarm stream, one alarm released per tick (binary heap) - baseline: linear scan.

Modules are connected: B's reachability decides whether A runs and which locations F
must link; the calendar changes the inputs of A, B, D and C.
Every output is checked against its invariants; a failed check is reported, never hidden.
"""
import time

from .modules import a_inventory as A, b_routes as B, c_windows as C, d_queue as D, f_network as F
from .loader import Road

DAYS = {
    1: dict(event="Normal", waves="none", dest=0, minutes=None, pen_double=False, mult={}, alarms=[], load=True),
    2: dict(event="Storm", waves=0, dest=1, minutes="x1.5", pen_double=False, mult={3: 2}, alarms=[9], load=True),
    3: dict(event="Food shortage", waves=1, dest=2, minutes=None, pen_double=False, mult={0: 2}, alarms=[], load=True),
    4: dict(event="Dangerous area", waves=2, dest=0, minutes=None, pen_double=True, mult={}, alarms=[], load=True),
    5: dict(event="Medical emergency", waves=3, dest=1, minutes=None, pen_double=False, mult={2: 3}, alarms=[10], load=True),
    6: dict(event="Flood", waves="all", dest=2, minutes=None, pen_double=False, mult={}, alarms=[], load=True),
    7: dict(event="Evacuation", waves="all", dest=0, minutes=None, pen_double=False, mult={}, alarms=[], load=False),
}
CAT = {0: "Food", 1: "Water", 2: "Medicine", 3: "Tool", 4: "Rare"}


def _timed(fn, *a, **k):
    t = time.perf_counter()
    r = fn(*a, **k)
    return r, time.perf_counter() - t


def day_world(case, day):
    spec = DAYS[day]
    if spec["waves"] == "none":
        closed = []
    elif spec["waves"] == "all":
        closed = case.all_wave_roads()
    else:
        closed = case.wave_roads(spec["waves"])
    roads = case.roads
    if spec["minutes"] == "x1.5":
        roads = [Road(r.no, r.u, r.v, (3 * r.minutes + 1) // 2, r.cable) for r in roads]  # ceil(1.5 m)
    penalty = list(case.penalty)
    if spec["pen_double"]:
        penalty = [p * 2 if p >= 2 else p for p in penalty]
    dest = case.targets[spec["dest"]]
    values = A.day_values(case.crates, spec["mult"])
    alarms = D.with_extra_alarms(case.alarms, spec["alarms"]) if spec["alarms"] else case.alarms
    windows = C.available_on_day(case.windows, day)
    return dict(spec=spec, closed=sorted(set(closed)), roads=roads, penalty=penalty, dest=dest,
                values=values, alarms=alarms, windows=windows)


def check_route(adj, path, cost, src, dest):
    if path is None:
        return True
    if path[0] != src or path[-1] != dest:
        return False
    return B.path_cost(adj, path) == cost


def check_load(res, crates, values, capacity):
    by = {c.id: (c.weight, v) for c, v in zip(crates, values)}
    w = sum(by[i][0] for i in res.chosen)
    v = sum(by[i][1] for i in res.chosen)
    return w <= capacity and w == res.weight and v == res.value and len(set(res.chosen)) == len(res.chosen)


def check_windows(res, windows):
    by = {w.id: w for w in windows}
    if any(i not in by for i in res.chosen):
        return False
    sel = sorted((by[i] for i in res.chosen), key=lambda w: w.start)
    return all(a.finish <= b.start for a, b in zip(sel, sel[1:])) and sum(w.value for w in sel) == res.value


def check_queue(res, alarms):
    arrive = {a.id: a.tick for a in alarms}
    ticks = [t for t, _ in res.releases]
    one_per_tick = len(ticks) == len(set(ticks)) and ticks == sorted(ticks)
    present = all(arrive[i] <= t for t, i in res.releases)
    complete = sorted(i for _, i in res.releases) == sorted(arrive)
    return one_per_tick and present and complete


def check_cable(res, V, roads, closed, reach_count):
    closed = set(closed)
    by = {r.no: r for r in roads}
    if any(no in closed for no in res.roads) or len(res.roads) != reach_count - 1:
        return False
    parent = list(range(V))

    def f(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for no in res.roads:
        r = by[no]
        a, b = f(r.u), f(r.v)
        if a == b:
            return False  # cycle
        parent[a] = b
    return res.cost == sum(by[no].cable for no in res.roads)


def run_day(case, day):
    w = day_world(case, day)
    spec = w["spec"]
    out = {"day": day, "event": spec["event"], "dest": w["dest"], "closed": w["closed"], "checks": {}}
    adj = B.build_graph(case.V, w["roads"], w["penalty"], w["closed"])

    # --- Module B: route
    (dist, parent), tb = _timed(B.dijkstra, adj, 0)
    hops, bpar, order = B.bfs(adj, 0)
    reach = len(order)
    out["reachable_count"] = reach
    out["time_route"] = tb
    if dist[w["dest"]] == float("inf"):
        out["trip"] = False
        out["route"] = None
        out["route_cost"] = None
        out["bfs_route"] = None
        out["bfs_cost"] = None
    else:
        out["trip"] = True
        p = B.path_to(parent, 0, w["dest"])
        bp = B.path_to(bpar, 0, w["dest"])
        out["route"] = p
        out["route_cost"] = dist[w["dest"]]
        out["bfs_route"] = bp
        out["bfs_cost"] = B.path_cost(adj, bp)
        out["checks"]["route uses open roads, cost recomputed"] = check_route(adj, p, dist[w["dest"]], 0, w["dest"])
        out["checks"]["fewest-roads route uses open roads"] = B.path_cost(adj, bp) is not None
    (_, _), tbf = _timed(B.bellman_ford, adj, 0)
    out["time_route_baseline"] = tbf

    # --- Module F: cable over today's reachable locations
    cab, tf = _timed(F.kruskal, case.V, w["roads"], w["penalty"], w["closed"], 0)
    cabp, tfp = _timed(F.prim_heap, case.V, w["roads"], w["penalty"], w["closed"], 0)
    out["cable"] = cab
    out["cable_baseline_cost"] = cabp.cost
    out["time_cable"], out["time_cable_baseline"] = tf, tfp
    out["checks"]["cable tree spans every reachable location"] = check_cable(cab, case.V, w["roads"], w["closed"], reach) and cab.covered == reach
    out["checks"]["Kruskal cost == Prim cost"] = cab.cost == cabp.cost

    # --- Module A: load (only days 1-6 and only if the trip is made)
    if spec["load"] and out["trip"]:
        ld, ta = _timed(A.load_truck, case.crates, case.capacity, w["values"], "dp")
        lg, tg = _timed(A.load_truck, case.crates, case.capacity, w["values"], "greedy")
        out["load"], out["load_baseline"] = ld, lg
        out["time_load"], out["time_load_baseline"] = ta, tg
        out["checks"]["load within capacity, values of the day"] = check_load(ld, case.crates, w["values"], case.capacity)
        out["checks"]["greedy load within capacity"] = check_load(lg, case.crates, w["values"], case.capacity)
        cats = {}
        byid = {c.id: c for c in case.crates}
        for i in ld.chosen:
            cats[byid[i].cat] = cats.get(byid[i].cat, 0) + 1
        out["load_cats"] = cats
    else:
        out["load"] = out["load_baseline"] = None
        out["load_skipped"] = "no loading on day 7" if not spec["load"] else "trip skipped (destination unreachable)"

    # --- Module C: windows
    wins = w["windows"]
    out["windows_available"] = len(wins)
    cnt, tc = _timed(C.earliest_finish, wins)
    val, tv = _timed(C.weighted_dp, wins)
    gv, tgv = _timed(C.greedy_value, wins)
    out["win_count"], out["win_value"], out["win_baseline"] = cnt, val, gv
    out["time_windows"], out["time_windows_baseline"] = tc + tv, tgv
    out["checks"]["count schedule pairwise compatible"] = check_windows(cnt, wins)
    out["checks"]["value schedule pairwise compatible"] = check_windows(val, wins)
    out["checks"]["no unavailable window used"] = all((i + day) % 5 != 0 for i in cnt.chosen + val.chosen)

    # --- Module D: alarms
    al = w["alarms"]
    qh, tq = _timed(D.run_heap, al)
    qs, tqs = _timed(D.run_scan, al)
    out["queue"] = qh
    out["queue_summary"] = qh.summary(al)
    out["alarms"] = len(al)
    out["extra_alarms"] = spec["alarms"]
    out["time_queue"], out["time_queue_baseline"] = tq, tqs
    out["checks"]["one alarm per tick, only present alarms, all released"] = check_queue(qh, al)
    out["checks"]["heap order == linear-scan order"] = qh.releases == qs.releases
    if spec["alarms"]:
        added = [a.id for a in al if a.tick == 0][-len(spec["alarms"]):]
        pos = {i: k for k, (_, i) in enumerate(qh.releases)}
        out["extra_alarm_release_ticks"] = [qh.releases[pos[i]][0] for i in added]
    return out


def run_campaign(case):
    days = [run_day(case, d) for d in range(1, 8)]
    return days


def _fmt_route(p, limit=14):
    if p is None:
        return "-"
    if len(p) <= limit:
        return " -> ".join(map(str, p))
    return " -> ".join(map(str, p[:6])) + " -> ... -> " + " -> ".join(map(str, p[-5:])) + " (%d roads)" % (len(p) - 1)


def render(case, days):
    L = []
    a = L.append
    a("=" * 78)
    a("LIFELINE seven-day campaign  case %s  tier %s  scenario %d  V=%d E=%d crates=%d windows=%d alarms=%d"
      % (case.case_id, case.tier, case.scenario, case.V, len(case.roads), len(case.crates), len(case.windows), len(case.alarms)))
    a("targets %s, capacity %d, waves %s" % (case.targets, case.capacity,
                                              {k: len(v) for k, v in case.waves.items()}))
    a("=" * 78)
    for d in days:
        spec = DAYS[d["day"]]
        a("")
        a("Day %d - %s" % (d["day"], d["event"]))
        a("  INPUT     destination %d; closed roads: %d %s; minutes %s; penalties %s; value multipliers %s; extra alarms %s"
          % (d["dest"], len(d["closed"]), ("(" + ",".join(map(str, d["closed"][:10])) + ("..." if len(d["closed"]) > 10 else "") + ")") if d["closed"] else "",
             spec["minutes"] or "as given", "doubled if >= 2" if spec["pen_double"] else "as given",
             {CAT[k]: "x%d" % v for k, v in spec["mult"].items()} or "none", spec["alarms"] or "none"))
        a("  ROUTE     reachable locations %d of %d" % (d["reachable_count"], case.V))
        if d["trip"]:
            a("            cheapest (Dijkstra): cost %d via %s" % (d["route_cost"], _fmt_route(d["route"])))
            a("            fewest roads (BFS) : cost %d via %s" % (d["bfs_cost"], _fmt_route(d["bfs_route"])))
        else:
            a("            destination %d is UNREACHABLE today -> trip skipped, truck not loaded" % d["dest"])
        cab = d["cable"]
        a("  CABLE     Kruskal: %d roads, cable cost %d, links %d locations (Prim baseline cost %d)"
          % (len(cab.roads), cab.cost, cab.covered, d["cable_baseline_cost"]))
        if d["load"] is not None:
            ld, lg = d["load"], d["load_baseline"]
            cats = ", ".join("%s %d" % (CAT[k], v) for k, v in sorted(d["load_cats"].items()))
            a("  LOAD      DP: value %d, weight %d/%d, %d crates [%s]" % (ld.value, ld.weight, case.capacity, len(ld.chosen), cats))
            a("            greedy baseline: value %d (%.1f%% of DP)" % (lg.value, 100.0 * lg.value / ld.value if ld.value else 100.0))
        else:
            a("  LOAD      none (%s)" % d["load_skipped"])
        a("  WINDOWS   %d available; most windows: %d (EF greedy); most value: %d with %d windows (DP); value-greedy baseline: %d"
          % (d["windows_available"], d["win_count"].count, d["win_value"].value, d["win_value"].count, d["win_baseline"].value))
        q = d["queue_summary"]
        extra = ""
        if d.get("extra_alarm_release_ticks"):
            extra = "; added alarm(s) released at tick %s" % d["extra_alarm_release_ticks"]
        a("  ALARMS    %d alarms released over ticks 0..%s; mean wait %.1f ticks, max wait %d, priority>=9 mean wait %.1f, max backlog %d%s"
          % (q["released"], q["last_tick"], q["mean_wait"], q["max_wait"], q["mean_wait_p9plus"], q["max_backlog"], extra))
        a("  TIME (s)  route %.4f (BF %.4f) | cable %.4f (Prim %.4f) | load %s | windows %.4f (greedy %.4f) | queue %.4f (scan %.4f)"
          % (d["time_route"], d["time_route_baseline"], d["time_cable"], d["time_cable_baseline"],
             ("%.4f (greedy %.4f)" % (d["time_load"], d["time_load_baseline"])) if d["load"] is not None else "-",
             d["time_windows"], d["time_windows_baseline"], d["time_queue"], d["time_queue_baseline"]))
        bad = [k for k, v in d["checks"].items() if not v]
        a("  CHECKS    %d/%d passed%s" % (len(d["checks"]) - len(bad), len(d["checks"]), (" FAILED: " + "; ".join(bad)) if bad else ""))
    a("")
    a("SUMMARY (primary vs baseline)")
    a("  day  trip  route cost (Dij/BFS)   load value (DP/greedy)   window value (DP/greedy)   queue time s (heap/scan)")
    for d in days:
        rc = "%d/%d" % (d["route_cost"], d["bfs_cost"]) if d["trip"] else "skipped"
        lv = "%d/%d" % (d["load"].value, d["load_baseline"].value) if d["load"] is not None else "-"
        a("  %3d  %-4s  %-22s %-24s %-26s %.4f/%.4f" % (d["day"], "yes" if d["trip"] else "no", rc, lv,
                                                      "%d/%d" % (d["win_value"].value, d["win_baseline"].value),
                                                      d["time_queue"], d["time_queue_baseline"]))
    hard = difficult_notes(case, days)
    if hard:
        a("")
        a("DIFFICULT SITUATIONS DETECTED")
        for h in hard:
            a("  - " + h)
    return "\n".join(L)


def difficult_notes(case, days):
    notes = []
    for d in days:
        if not d["trip"]:
            notes.append("day %d: destination %d unreachable after closures; trip skipped instead of returning a fake route"
                         % (d["day"], d["dest"]))
        if d["trip"] and d["bfs_cost"] is not None and d["route_cost"] and d["bfs_cost"] >= 1.5 * d["route_cost"]:
            notes.append("day %d: fewest-roads route costs %d = %.2fx the cheapest route %d (shortest looks cheapest trap)"
                         % (d["day"], d["bfs_cost"], d["bfs_cost"] / d["route_cost"], d["route_cost"]))
        if d["load"] is not None and d["load"].value and d["load_baseline"].value < 0.8 * d["load"].value:
            notes.append("day %d: value-per-kg greedy loads only %.1f%% of the optimal value (best-looking-crate trap)"
                         % (d["day"], 100.0 * d["load_baseline"].value / d["load"].value))
        if d["win_baseline"].value < 0.8 * d["win_value"].value:
            notes.append("day %d: value-greedy windows reach only %.1f%% of the optimal value"
                         % (d["day"], 100.0 * d["win_baseline"].value / d["win_value"].value))
    return notes


def summary_rows(case, days):
    rows = []
    for d in days:
        q = d["queue_summary"]
        rows.append({
            "case_id": case.case_id, "tier": case.tier, "day": d["day"], "event": d["event"], "destination": d["dest"],
            "closed_roads": len(d["closed"]), "reachable": d["reachable_count"], "trip": int(d["trip"]),
            "route_cost": d["route_cost"] if d["trip"] else "", "bfs_route_cost": d["bfs_cost"] if d["trip"] else "",
            "cable_cost": d["cable"].cost, "cable_roads": len(d["cable"].roads),
            "load_value_dp": d["load"].value if d["load"] else "", "load_value_greedy": d["load_baseline"].value if d["load"] else "",
            "load_weight": d["load"].weight if d["load"] else "",
            "windows_count": d["win_count"].count, "windows_value_dp": d["win_value"].value,
            "windows_value_greedy": d["win_baseline"].value, "alarms": d["alarms"], "mean_wait": round(q["mean_wait"], 3),
            "max_backlog": q["max_backlog"], "time_queue_heap_s": round(d["time_queue"], 6),
            "time_queue_scan_s": round(d["time_queue_baseline"], 6),
            "checks_passed": sum(d["checks"].values()), "checks_total": len(d["checks"]),
        })
    return rows
