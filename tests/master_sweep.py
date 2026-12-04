#!/usr/bin/env python3
"""Whole-master verification sweep (Section 7.2 "trusted reference" + Section 4.3 "Defects").

The pytest suite checks our group's test set (54 seed-35 sample cases). This script runs the
cheap contract checks on EVERY case of the master dataset:

  * tier S claims (computed by each authoring group by exhaustive search):
      cargo_opt (module A DP), window_count_opt and window_value_opt (module C),
      drum_opt (module G DP), tour_opt (module H Held-Karp), cover_min (module H search)
  * the stored count of every radio phrase (module E KMP; every start, overlaps included)
  * edit distance of the first report pair <= edit_bound, and the edit script replays (module E)
  * the planted data, checked by independent verifiers written here:
      safety_planted satisfies every rule, the planted ration items sum to rations_target,
      sensor_cover touches every edge with at most sensor_k nodes, the planted tour visits every
      site once and has length tour_length (Manhattan, as in Iteration 1)
  * our solvers on the planted problems: DPLL finds an assignment, the subset-sum DP hits the
    target, the bounded search finds a cover of size <= k (all with a time limit)
  * every target is reachable from the HQ on the open map (module B)

A disagreement is either a defect in the case or a difference of interpretation between groups;
results/master_sweep.txt lists each one with its case_id so it can be reported (Section 4.3).

    python tests/master_sweep.py [--data DIR] [--limit N] [--timeout S]
"""
import argparse
import csv
import os
import sys
import time
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))

from lifeline.loader import load, default_data_path  # noqa: E402
from lifeline.core.util import Deadline, Timeout  # noqa: E402
from lifeline.modules import (a_inventory as A, b_routes as B, c_windows as C, e_radio as E,  # noqa: E402
                              g_chains as G, h_hard as H)


# ---------------------------------------------------------------- independent verifiers

def planted_assignment_ok(rules, planted):
    for lits in rules:
        if not any((planted.get(abs(l), 0) == 1) == (l > 0) for l in lits if l != 0):
            return False
    return True


def cover_ok(edges, cover):
    s = set(cover)
    return all(u in s or v in s for u, v in edges)


def manhattan_tour(sites, order):
    n = len(order)
    return sum(abs(sites[order[i]][0] - sites[order[(i + 1) % n]][0]) +
               abs(sites[order[i]][1] - sites[order[(i + 1) % n]][1]) for i in range(n))


# ---------------------------------------------------------------- sweep

def checks(c, timeout):
    """Yield (check name, status, detail); status is ok / FAIL / DNF / skip."""
    def timed(name, fn):
        try:
            return fn(Deadline(timeout))
        except Timeout:
            raise _DNF(name)

    # tier S claims
    if c.tier == "S" and c.claims:
        cl = c.claims
        yield ("claim_cargo", *_cmp(A.load_truck(c.crates, c.capacity).value, cl["cargo_opt"]))
        yield ("claim_window_count", *_cmp(C.earliest_finish(c.windows).count, cl["window_count_opt"]))
        yield ("claim_window_value", *_cmp(C.weighted_dp(c.windows).value, cl["window_value_opt"]))
        yield ("claim_drum", *_cmp(G.drum_dp(c.drum_prices)[0], cl["drum_opt"]))
        if len(c.sites) <= 16:
            yield ("claim_tour", *_cmp(H.held_karp(c.sites)[0], cl["tour_opt"]))
        else:
            yield ("claim_tour", "skip", "%d sites > 16" % len(c.sites))
        try:
            cv = timed("claim_cover", lambda dl: H.min_cover(c.sensor_nodes, c.sensor_edges, None, dl))
            yield ("claim_cover", *_cmp(len(cv), cl["cover_min"]))
        except _DNF:
            yield ("claim_cover", "DNF", "> %d s" % timeout)
    # radio
    bad = [(no, len(E.kmp_search(c.log, p)), cnt) for no, p, cnt in c.patterns if len(E.kmp_search(c.log, p)) != cnt]
    yield ("pattern_counts", "ok" if not bad else "FAIL",
           "" if not bad else "; ".join("pattern %d: found %d, stored %d" % b for b in bad))
    if c.report_a or c.report_b:
        d, sc = E.edit_distance(c.report_a, c.report_b)
        replay = E.apply_script(c.report_a, c.report_b, sc) == c.report_b
        yield ("edit_bound", "ok" if d <= c.edit_bound and replay else "FAIL",
               "distance %d, edit_bound %d, replay %s" % (d, c.edit_bound, replay))
    # planted data (independent verifiers)
    yield ("planted_safety", "ok" if planted_assignment_ok(c.safety_rules, c.safety_planted) else "FAIL", "")
    psum = sum(v for v, p in zip(c.rations, c.rations_planted) if p)
    yield ("planted_rations", "ok" if psum == c.rations_target else "FAIL",
           "" if psum == c.rations_target else "planted sum %d, target %d" % (psum, c.rations_target))
    okc = cover_ok(c.sensor_edges, c.sensor_cover) and len(set(c.sensor_cover)) <= c.sensor_k
    yield ("planted_cover", "ok" if okc else "FAIL",
           "" if okc else "cover of %d nodes, k %d, covers all: %s" % (len(set(c.sensor_cover)), c.sensor_k,
                                                                       cover_ok(c.sensor_edges, c.sensor_cover)))
    perm = sorted(c.tour) == list(range(len(c.sites)))
    tl = manhattan_tour(c.sites, c.tour) if perm and c.tour else None
    yield ("planted_tour", "ok" if perm and tl == c.tour_length else "FAIL",
           "" if perm and tl == c.tour_length else "permutation %s, length %s, tour_length %d" % (perm, tl, c.tour_length))
    # our solvers on the planted problems
    for name, fn, ok in (
            ("solve_safety", lambda dl: H.dpll(c.safety_vars, c.safety_rules, None, dl),
             lambda r: r is not None and H.verify_assignment(c.safety_rules, r)),
            ("solve_rations", lambda dl: H.subset_sum_dp(c.rations, c.rations_target, None, dl),
             lambda r: r is not None and sum(c.rations[i] for i in r) == c.rations_target),
            ("solve_cover", lambda dl: H.cover_bounded(c.sensor_nodes, c.sensor_edges, c.sensor_k, None, dl),
             lambda r: r is not None and len(r) <= c.sensor_k and H.is_cover(c.sensor_edges, r))):
        try:
            r = timed(name, fn)
            yield (name, "ok" if ok(r) else "FAIL", "")
        except _DNF:
            yield (name, "DNF", "> %d s" % timeout)
    # network: every target reachable on the open map
    unreach = [t for t in c.targets if not B.plan_route(c.V, c.roads, c.penalty, 0, t).ok]
    yield ("targets_reachable", "ok" if not unreach else "FAIL",
           "" if not unreach else "unreachable targets %s" % unreach)


class _DNF(Exception):
    pass


def _cmp(ours, stored):
    return ("ok", "") if ours == stored else ("FAIL", "ours %s, stored %s" % (ours, stored))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=default_data_path(ROOT))
    ap.add_argument("--limit", type=int, default=0, help="only the first N cases (smoke run)")
    ap.add_argument("--timeout", type=int, default=20, help="seconds per solver call")
    ap.add_argument("--out", default=os.path.join(ROOT, "results"))
    args = ap.parse_args(argv)
    ds = load(args.data, cache_dir=os.path.join(ROOT, ".cache"))
    ids = ds.case_ids()[:args.limit] if args.limit else ds.case_ids()
    os.makedirs(args.out, exist_ok=True)
    rows, tally = [], defaultdict(Counter)
    t0 = time.time()
    for i, cid in enumerate(ids):
        try:
            c = ds.case(cid)
            for name, status, detail in checks(c, args.timeout):
                tally[name][status] += 1
                if status != "ok":
                    rows.append(dict(case_id=cid, group_no=c.group_no, tier=c.tier, check=name, status=status, detail=detail))
        except Exception as e:  # a malformed case must not stop the sweep
            tally["case_loads"]["FAIL"] += 1
            rows.append(dict(case_id=cid, group_no="", tier="", check="case_loads", status="FAIL", detail=repr(e)[:200]))
        if (i + 1) % 250 == 0:
            print("%d / %d cases, %.0f s" % (i + 1, len(ids), time.time() - t0), flush=True)
    el = time.time() - t0
    with open(os.path.join(args.out, "master_sweep.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["case_id", "group_no", "tier", "check", "status", "detail"])
        w.writeheader()
        w.writerows(rows)
    L = ["MASTER-DATASET VERIFICATION SWEEP",
         "data: %s, version %s, sha256 %s" % (os.path.relpath(str(ds.source), ROOT), ds.version, ds.checksum),
         "cases checked: %d of %d, %.0f s, solver time limit %d s per call" % (len(ids), len(ds.case_ids()), el, args.timeout),
         "", "%-20s %7s %6s %6s %6s" % ("check", "ok", "FAIL", "DNF", "skip")]
    for name in tally:
        t = tally[name]
        L.append("%-20s %7d %6d %6d %6d" % (name, t["ok"], t["FAIL"], t["DNF"], t["skip"]))
    by_group = defaultdict(set)
    for r in rows:
        if r["status"] == "FAIL":
            by_group[r["group_no"]].add(r["check"])
    L += ["", "FAIL by authoring group (candidate defects to report to the TAs with the case_id):"]
    for g in sorted(by_group, key=lambda x: (len(x), x)):
        n = sum(1 for r in rows if r["group_no"] == g and r["status"] == "FAIL")
        L.append("  group %-4s %4d failing checks: %s" % (g, n, ", ".join(sorted(by_group[g]))))
    L += ["", "Every non-ok row (case_id, check, detail) is in results/master_sweep.csv."]
    txt = "\n".join(L)
    print(txt)
    with open(os.path.join(args.out, "master_sweep.txt"), "w", encoding="utf-8") as f:
        f.write(txt + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
