#!/usr/bin/env python3
"""LIFELINE experiments (Section 7.3).

Protocol for every (experiment, algorithm, size):
  * the instance is built first (data loading and instance building are NOT timed),
  * one warm-up run (discarded, but its operation counts are recorded - counts are
    deterministic),
  * 5 timed runs with time.perf_counter, single process, single thread:
    time_s = median, time_iqr_s = Q3 - Q1 (statistics.quantiles, inclusive method),
  * one extra run under tracemalloc: mem_bytes = peak memory allocated by the call,
    i.e. memory beyond the input (skipped when the median run exceeds MEM_SKIP_S),
  * DNF rule: every run has a 300 s deadline. A size whose run is predicted (from
    the local growth of the two previous sizes) to exceed 300 s is not started and
    is recorded as DNF with the predicted time in the note.

Writes results/results.csv (one row per run configuration) with the columns
module, experiment, algorithm, instance, size, size2, time_s, time_iqr_s, ops,
mem_bytes, status, note.
"""
import argparse
import csv
import gc
import math
import os
import platform
import random
import statistics
import sys
import time
import tracemalloc

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))

from lifeline.loader import load, default_data_path  # noqa: E402
from lifeline import pool  # noqa: E402
from lifeline import selection as SL  # noqa: E402
from lifeline.core.util import Deadline, Timeout, NO_DEADLINE  # noqa: E402
from lifeline.core.sorting import merge_sort, quicksort_first_pivot  # noqa: E402
from lifeline.modules import (a_inventory as A, b_routes as B, c_windows as C, d_queue as D,  # noqa: E402
                              e_radio as E, f_network as F, g_chains as G, h_hard as H, i_nearest as I)

S = SL.GROUP_SEED  # group seed (35)
DNF_S = 300.0     # 5-minute rule
MEM_SKIP_S = 20.0
REPS = 5
COLUMNS = ["module", "experiment", "algorithm", "instance", "size", "size2", "time_s", "time_iqr_s",
           "ops", "mem_bytes", "status", "note"]


# ============================================================ measurement

def measure(fn, deadline_s=DNF_S):
    """fn(stats, deadline) -> result. Returns dict with timing, ops stats, result."""
    gc.collect()
    stats = {}
    try:
        t0 = time.perf_counter()
        res = fn(stats, Deadline(deadline_s))
        warm = time.perf_counter() - t0
    except Timeout:
        return {"status": "DNF", "warm": deadline_s, "stats": stats}
    times = []
    for _ in range(REPS):
        gc.collect()
        t0 = time.perf_counter()
        fn(None, NO_DEADLINE)
        times.append(time.perf_counter() - t0)
    med = statistics.median(times)
    q = statistics.quantiles(times, n=4, method="inclusive")
    mem = ""
    if med <= MEM_SKIP_S:
        gc.collect()
        tracemalloc.start()
        fn(None, NO_DEADLINE)
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        mem = peak
    return {"status": "OK", "time": med, "iqr": q[2] - q[0], "mem": mem, "stats": stats, "result": res, "warm": warm}


class Runner:
    def __init__(self, out_csv, quick=False):
        self.rows = []
        self.out_csv = out_csv
        self.quick = quick
        self.history = {}  # (exp, alg) -> list of (size, time)

    def predicted(self, exp, alg, size):
        h = [x for x in self.history.get((exp, alg), []) if x[1] is not None]
        if len(h) < 2:
            return None
        (s1, t1), (s2, t2) = h[-2], h[-1]
        if t1 <= 0 or t2 <= 0 or not (s1 < s2 < size):
            return None
        # local growth: if sizes grow geometrically use a power law, else exponential
        if s2 / s1 >= 1.5:
            b = math.log(t2 / t1) / math.log(s2 / s1)
            return t2 * (size / s2) ** b
        r = (t2 / t1) ** (1.0 / (s2 - s1))
        return t2 * r ** (size - s2)

    def run(self, module, exp, alg, instance, size, size2, fn, ops_key, note_fn=None, predict=True):
        # predict=False for experiments over unrelated cases (H1b): a growth rate between two
        # different cases says nothing about a third; the 300 s deadline still applies
        pred = self.predicted(exp, alg, size) if predict else None
        if pred is not None and pred > DNF_S:
            row = dict(module=module, experiment=exp, algorithm=alg, instance=instance, size=size, size2=size2,
                       time_s="", time_iqr_s="", ops="", mem_bytes="", status="DNF",
                       note="not started: predicted %.0f s > 300 s from the two previous sizes" % pred)
            self._emit(row)
            self.history.setdefault((exp, alg), []).append((size, None))
            return None
        m = measure(fn)
        if m["status"] == "DNF":
            row = dict(module=module, experiment=exp, algorithm=alg, instance=instance, size=size, size2=size2,
                       time_s="", time_iqr_s="", ops="", mem_bytes="", status="DNF",
                       note="warm-up run exceeded 300 s")
            self._emit(row)
            self.history.setdefault((exp, alg), []).append((size, None))
            return None
        st = m["stats"]
        ops = ops_key(st) if callable(ops_key) else st.get(ops_key, "")
        extra = {k: v for k, v in st.items() if isinstance(v, (int, float))}
        note = ""
        if note_fn is not None:
            try:
                note = note_fn(m["result"])
            except Exception as e:  # a note must never hide a measurement
                note = "note failed: %s" % e
        note = (note + "; " if note else "") + "counts " + ",".join("%s=%s" % kv for kv in sorted(extra.items()))
        row = dict(module=module, experiment=exp, algorithm=alg, instance=instance, size=size, size2=size2,
                   time_s="%.6g" % m["time"], time_iqr_s="%.3g" % m["iqr"], ops=ops, mem_bytes=m["mem"],
                   status="OK", note=note)
        self._emit(row)
        self.history.setdefault((exp, alg), []).append((size, m["time"]))
        return m["result"]

    def fail(self, module, exp, alg, instance, size, size2, msg):
        self._emit(dict(module=module, experiment=exp, algorithm=alg, instance=instance, size=size, size2=size2,
                        time_s="", time_iqr_s="", ops="", mem_bytes="", status="FAIL", note=msg))

    def _emit(self, row):
        self.rows.append(row)
        print("%-2s %-22s %-20s %-10s size=%-7s %-4s t=%-10s ops=%-10s %s" % (
            row["module"], row["experiment"], row["algorithm"], row["instance"], row["size"], row["status"],
            row["time_s"], row["ops"], row["note"][:70]), flush=True)
        with open(self.out_csv, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COLUMNS)
            w.writeheader()
            w.writerows(self.rows)


def sizes(full, quick, q):
    return full[:q] if quick else full


# ============================================================ experiments

def exp_A(ds, R):
    # A1: DP vs greedy on pooled crates (pool starts at the tier-L sample case)
    start = pool.sample(ds, "L", 1, S)[0]
    for n in sizes([32, 64, 128, 256, 512, 1024, 2048], R.quick, 3):
        cr = pool.pool_crates(ds, n, start)
        ids = [c.id for c in cr]
        ws = [c.weight for c in cr]
        vs = [c.value for c in cr]
        W = (2 * sum(ws)) // 5  # capacity = 40% of total weight
        opt = R.run("A", "A1_knapsack_scaling", "knapsack-dp", "pool@" + start, n, W,
                    lambda st, dl: A.knapsack_dp(ids, ws, vs, W, st, dl), "cells",
                    lambda r: "value=%d" % r.value)
        R.run("A", "A1_knapsack_scaling", "greedy-ratio", "pool@" + start, n, W,
              lambda st, dl: A.greedy_ratio(ids, ws, vs, W, st, st), lambda st: st.get("comparisons", 0) + st.get("items_examined", 0),
              (lambda r, o=opt: "value=%d, %.4f of optimum" % (r.value, r.value / o.value)) if opt else None)
    # A2: exhaustive vs DP on small pools (tier-S sample start)
    start = pool.sample(ds, "S", 1, S)[0]
    for n in sizes([8, 10, 12, 15, 19, 24], R.quick, 3):
        cr = pool.pool_crates(ds, n, start)
        ids = [c.id for c in cr]
        ws = [c.weight for c in cr]
        vs = [c.value for c in cr]
        W = (2 * sum(ws)) // 5
        R.run("A", "A2_knapsack_exact", "exhaustive", "pool@" + start, n, W,
              lambda st, dl: A.exhaustive(ids, ws, vs, W, st, dl), "subsets", lambda r: "value=%d" % r.value)
        R.run("A", "A2_knapsack_exact", "knapsack-dp", "pool@" + start, n, W,
              lambda st, dl: A.knapsack_dp(ids, ws, vs, W, st, dl), "cells", lambda r: "value=%d" % r.value)
    # A3: ordering on the dock-order trap (case 46): merge sort vs first-pivot quicksort,
    # crates sorted by ratio (the greedy's preprocessing key), dock order vs shuffled
    t46 = SL.picks(ds, S)["trap46"]
    c46 = ds.case(t46).crates
    for n in sizes([125, 250, 500, 1000, 2000], R.quick, 3):
        cr = c46[:n]
        sh = list(cr)
        random.Random(S + n).shuffle(sh)

        def less(a, b):
            x, y = a.value * b.weight, b.value * a.weight
            return x > y if x != y else a.id < b.id
        for label, data in (("dock-order", cr), ("shuffled", sh)):
            R.run("A", "A3_sort_dock_order", "merge-sort", "%s %s" % (t46, label), n, "",
                  lambda st, dl, d=data: merge_sort(d, less, st), lambda st: st.get("comparisons", 0) + st.get("moves", 0))
            R.run("A", "A3_sort_dock_order", "quicksort-first-pivot", "%s %s" % (t46, label), n, "",
                  lambda st, dl, d=data: quicksort_first_pivot(d, less, st, dl),
                  lambda st: st.get("comparisons", 0) + st.get("moves", 0),
                  None)


def exp_B(ds, R):
    for V in sizes([250, 500, 1000, 2000, 4000, 8000, 16000], R.quick, 3):
        V_, roads, pen = pool.synthetic_network(V, S, extra_per_node=1.0)
        adj = B.build_graph(V_, roads, pen)
        E2 = sum(len(a) for a in adj)
        d = R.run("B", "B1_route_scaling", "dijkstra-heap", "synthetic", V, len(roads),
                  lambda st, dl: B.dijkstra(adj, 0, st, dl), lambda st: st.get("relaxations", 0) + st.get("queue_ops", 0))
        R.run("B", "B1_route_scaling", "bellman-ford", "synthetic", V, len(roads),
              lambda st, dl: B.bellman_ford(adj, 0, st, dl), "relaxations",
              (lambda r, dd=d: "agrees with Dijkstra: %s" % (r[0] == dd[0])) if d else None)
        R.run("B", "B1_route_scaling", "bfs", "synthetic", V, len(roads),
              lambda st, dl: B.bfs(adj, 0, st), "edges_examined")
    # B2: route quality on the shortest-looks-cheapest trap and on every case (no timing claim)
    t48 = SL.picks(ds, S)["trap48"]
    c = ds.case(t48)
    for t in c.targets:
        R.run("B", "B2_trap48_quality", "dijkstra-heap", "%s target %d" % (t48, t), c.V, len(c.roads),
              lambda st, dl: B.plan_route(c.V, c.roads, c.penalty, 0, t, stats=st), lambda st: st.get("relaxations", 0),
              lambda r: "cheapest=%d, fewest-roads cost=%d (%.2fx), roads %d vs %d" % (
                  r.cost, r.bfs_cost, r.bfs_cost / r.cost, len(r.path) - 1, len(r.bfs_path) - 1))


def exp_C(ds, R):
    start = pool.sample(ds, "M", 1, S)[0]
    for n in sizes([125, 250, 500, 1000, 2000, 4000, 8000, 16000], R.quick, 3):
        ws = pool.pool_windows(ds, n, start)
        R.run("C", "C1_windows_scaling", "earliest-finish", "pool@" + start, n, "",
              lambda st, dl: C.earliest_finish(ws, st, st), lambda st: st.get("comparisons", 0) + st.get("items_examined", 0),
              lambda r: "count=%d" % r.count)
        opt = R.run("C", "C1_windows_scaling", "weighted-dp", "pool@" + start, n, "",
                    lambda st, dl: C.weighted_dp(ws, st, st),
                    lambda st: st.get("comparisons", 0) + st.get("probes", 0) + st.get("cells", 0),
                    lambda r: "value=%d" % r.value)
        R.run("C", "C1_windows_scaling", "greedy-value", "pool@" + start, n, "",
              lambda st, dl: C.greedy_value(ws, st, st), lambda st: st.get("comparisons", 0) + st.get("items_examined", 0),
              (lambda r, o=opt: "value=%d, %.4f of optimum" % (r.value, r.value / o.value)) if opt else None)
    start = pool.sample(ds, "S", 1, S)[0]
    for n in sizes([8, 10, 12, 15, 19, 24, 30], R.quick, 3):
        ws = pool.pool_windows(ds, n, start)
        R.run("C", "C2_windows_exact", "exhaustive", "pool@" + start, n, "",
              lambda st, dl: C.exhaustive(ws, "value", st, dl), "subsets", lambda r: "value=%d" % r.value)
        R.run("C", "C2_windows_exact", "weighted-dp", "pool@" + start, n, "",
              lambda st, dl: C.weighted_dp(ws, st, st), lambda st: st.get("comparisons", 0) + st.get("probes", 0) + st.get("cells", 0),
              lambda r: "value=%d" % r.value)


def exp_D(ds, R):
    start = pool.sample(ds, "M", 1, S)[0]
    for n in sizes([500, 1000, 2000, 4000, 8000, 16000], R.quick, 3):
        al = pool.pool_alarms(ds, n, start)
        r = R.run("D", "D1_queue_scaling", "binary-heap", "pool@" + start, n, "",
                  lambda st, dl: D.run_heap(al, st, dl), lambda st: st.get("comparisons", 0) + st.get("moves", 0),
                  lambda r: "max_backlog=%d" % r.max_backlog)
        R.run("D", "D1_queue_scaling", "linear-scan", "pool@" + start, n, "",
              lambda st, dl: D.run_scan(al, st, dl), lambda st: st.get("comparisons", 0) + st.get("moves", 0),
              lambda r: "max_backlog=%d" % r.max_backlog)


def exp_E(ds, R):
    start = pool.sample(ds, "L", 1, S)[0]
    pat = ds.case(start).patterns[3][1]  # the length-12 phrase of the sample case
    for n in sizes([12500, 25000, 50000, 100000, 200000, 400000], R.quick, 3):
        txt = pool.pool_log(ds, n, start)
        R.run("E", "E1_search_scaling", "kmp", "pool@" + start, n, len(pat),
              lambda st, dl: E.kmp_search(txt, pat, st, dl), lambda st: st.get("char_comparisons", 0) + st.get("pre_comparisons", 0),
              lambda r: "occurrences=%d" % len(r))
        R.run("E", "E1_search_scaling", "naive", "pool@" + start, n, len(pat),
              lambda st, dl: E.naive_search(txt, pat, st, dl), "char_comparisons", lambda r: "occurrences=%d" % len(r))
    t49 = SL.picks(ds, S)["trap49"]
    c49 = ds.case(t49)
    pat = c49.patterns[5][1]  # length 40, near-miss
    full = len(c49.log)
    for n in sizes([full // 16, full // 8, full // 4, full // 2, full], R.quick, 3):
        txt = c49.log[:n]
        R.run("E", "E2_search_trap49", "kmp", t49, n, len(pat),
              lambda st, dl: E.kmp_search(txt, pat, st, dl), lambda st: st.get("char_comparisons", 0) + st.get("pre_comparisons", 0),
              lambda r: "occurrences=%d" % len(r))
        R.run("E", "E2_search_trap49", "naive", t49, n, len(pat),
              lambda st, dl: E.naive_search(txt, pat, st, dl), "char_comparisons", lambda r: "occurrences=%d" % len(r))
    # E3: edit distance on pooled reports
    a_all, b_all = [], []
    for cid in pool.consecutive(ds, pool.sample(ds, "M", 1, S)[0]):
        a_all.append(ds.case(cid).report_a)
        b_all.append(ds.case(cid).report_b)
        if sum(map(len, a_all)) > 5000 and sum(map(len, b_all)) > 5000:
            break
    A_, B_ = "_".join(a_all), "_".join(b_all)
    for m in sizes([64, 128, 256, 512, 1024, 2048], R.quick, 3):
        a, b = A_[:m], B_[:m]
        R.run("E", "E3_edit_scaling", "edit-dp", "pooled reports", m, m,
              lambda st, dl: E.edit_distance(a, b, st, dl), "cells", lambda r: "distance=%d" % r[0])
    # E4: Huffman vs fixed 6-bit code
    for n in sizes([12500, 25000, 50000, 100000, 200000, 400000], R.quick, 3):
        txt = pool.pool_log(ds, n, start)
        R.run("E", "E4_huffman_scaling", "huffman", "pool@" + start, n, "",
              lambda st, dl: E.huffman(txt, st), lambda st: st.get("symbols_counted", 0) + st.get("comparisons", 0),
              lambda r, nn=n: "bits=%d, %.4f of 6-bit" % (r[1], r[1] / (6.0 * nn)))
        R.run("E", "E4_huffman_scaling", "fixed-6bit", "pool@" + start, n, "",
              lambda st, dl: E.fixed_code(txt), lambda st: len(txt), lambda r: "bits=%d" % r[1])
    for cid in SL.picks(ds, S)["huffman_cases"]:
        c = ds.case(cid)
        R.run("E", "E5_huffman_quality", "huffman", cid, len(c.log), len(set(c.log)),
              lambda st, dl: E.huffman(c.log, st), lambda st: st.get("symbols_counted", 0),
              lambda r, cc=c: "scenario %d: %.4f of 6-bit (%d vs %d bits)" % (cc.scenario, r[1] / (6.0 * len(cc.log)), r[1], 6 * len(cc.log)))


def exp_F(ds, R):
    for V in sizes([250, 500, 1000, 2000, 4000, 8000, 16000], R.quick, 3):
        V_, roads, pen = pool.synthetic_network(V, S, extra_per_node=1.0)
        k = R.run("F", "F1_mst_scaling", "kruskal-uf", "synthetic", V, len(roads),
                  lambda st, dl: F.kruskal(V_, roads, pen, (), 0, st, st),
                  lambda st: st.get("edges_examined", 0) + st.get("find_steps", 0) + st.get("unions", 0) + st.get("comparisons", 0),
                  lambda r: "cost=%d" % r.cost)
        R.run("F", "F1_mst_scaling", "prim-heap", "synthetic", V, len(roads),
              lambda st, dl: F.prim_heap(V_, roads, pen, (), 0, st),
              lambda st: st.get("edges_examined", 0) + st.get("queue_ops", 0) + st.get("heap_comparisons", 0),
              (lambda r, kk=k: "cost=%d, equal to Kruskal: %s" % (r.cost, r.cost == kk.cost)) if k else None)
    for V in sizes([50, 100, 200, 400, 800], R.quick, 3):
        V_, roads, pen = pool.synthetic_network(V, S, extra_per_node=V / 4.0, tag=1)
        R.run("F", "F2_mst_dense", "kruskal-uf", "synthetic dense", V, len(roads),
              lambda st, dl: F.kruskal(V_, roads, pen, (), 0, st, st),
              lambda st: st.get("edges_examined", 0) + st.get("find_steps", 0) + st.get("unions", 0) + st.get("comparisons", 0),
              lambda r: "cost=%d" % r.cost)
        R.run("F", "F2_mst_dense", "prim-heap", "synthetic dense", V, len(roads),
              lambda st, dl: F.prim_heap(V_, roads, pen, (), 0, st),
              lambda st: st.get("edges_examined", 0) + st.get("queue_ops", 0) + st.get("heap_comparisons", 0),
              lambda r: "cost=%d" % r.cost)


def exp_G(ds, R):
    start = pool.sample(ds, "L", 1, S)[0]
    for n in sizes([16, 32, 64, 128, 256, 512], R.quick, 3):
        dims = pool.pool_list(ds, n + 1, "dims", start)
        opt = R.run("G", "G1_chain_scaling", "chain-dp", "pool@" + start, n, "",
                    lambda st, dl: G.matrix_chain_dp(dims, st, dl), "splits_tried", lambda r: "cost=%d" % r[0])
        R.run("G", "G1_chain_scaling", "left-to-right", "pool@" + start, n, "",
              lambda st, dl: G.left_to_right(dims, st), "cells",
              (lambda r, o=opt: "cost=%d, %.3fx optimum" % (r[0], r[0] / o[0])) if opt else None)
    # pool of drum prices starts at the test-set case with the longest drum
    longest = max(SL.sample_ids(ds, S), key=lambda cid: (len(ds.case(cid).drum_prices), cid))
    for L in sizes([64, 128, 256, 512, 1024, 2048, 4096], R.quick, 3):
        pr = pool.pool_list(ds, L, "drum_prices", longest)
        opt = R.run("G", "G2_drum_scaling", "drum-dp", "pool@" + longest, L, "",
                    lambda st, dl: G.drum_dp(pr, L, st, dl), "cells", lambda r: "price=%d" % r[0])
        R.run("G", "G2_drum_scaling", "drum-greedy", "pool@" + longest, L, "",
              lambda st, dl: G.drum_greedy(pr, L, st), "items_examined",
              (lambda r, o=opt: "price=%d, %.4f of optimum" % (r[0], r[0] / o[0])) if opt else None)


def exp_H(ds, R):
    # H1: SAT on real safety rules, cases chosen at about x1.4 steps of switch count
    for cid in sizes(SL.picks(ds, S)["sat_cases"], R.quick, 3):
        c = ds.case(cid)
        n, cl = c.safety_vars, c.safety_rules
        R.run("H", "H1_sat", "dpll", cid, n, len(cl),
              lambda st, dl: H.dpll(n, cl, st, dl), "search_nodes",
              lambda r: "satisfiable=%s, ratio=%.2f" % (r is not None, len(cl) / n))
        R.run("H", "H1_sat", "brute-sat", cid, n, len(cl),
              lambda st, dl: H.brute_sat(n, cl, st, dl), "assignments",
              lambda r: "satisfiable=%s" % (r is not None))
    # H1b: DPLL effort on every test-set case vs rules-per-switch ratio (data property)
    for c in ds.cases(ids=SL.sample_ids(ds, S)):
        n, cl = c.safety_vars, c.safety_rules
        R.run("H", "H1b_sat_all_cases", "dpll", c.case_id, n, len(cl),
              lambda st, dl: H.dpll(n, cl, st, dl), "search_nodes",
              lambda r: "ratio=%.3f" % (len(cl) / n), predict=False)
    # H2: subset sum
    start = pool.sample(ds, "S", 1, S)[0]
    for n in sizes([8, 10, 12, 15, 19, 24], R.quick, 3):
        vals = pool.pool_list(ds, n, "rations", start)
        T = sum(vals) // 2 + 1
        R.run("H", "H2_subset_exact", "brute-subset", "pool@" + start, n, T,
              lambda st, dl: H.brute_subset(vals, T, st, dl), "subsets", lambda r: "found=%s" % (r is not None))
        R.run("H", "H2_subset_exact", "subset-dp", "pool@" + start, n, T,
              lambda st, dl: H.subset_sum_dp(vals, T, st, dl), "cells", lambda r: "found=%s" % (r is not None))
    for n in sizes([25, 50, 100, 200, 400, 800], R.quick, 3):
        vals = pool.pool_list(ds, n, "rations", start)
        T = sum(vals) // 2 + 1
        R.run("H", "H2_subset_scaling", "subset-dp", "pool@" + start, n, T,
              lambda st, dl: H.subset_sum_dp(vals, T, st, dl), "cells", lambda r: "found=%s" % (r is not None))
    # H3: tours
    for n in sizes([6, 8, 10, 12, 14, 16], R.quick, 3):
        pts = pool.pool_sites(ds, n, start)
        hk = R.run("H", "H3_tour_exact", "held-karp", "pool@" + start, n, "",
                   lambda st, dl: H.held_karp(pts, st, dl), "states", lambda r: "length=%d" % r[0])
        R.run("H", "H3_tour_exact", "nn+2opt", "pool@" + start, n, "",
              lambda st, dl: H.nn_two_opt(pts, st, dl), lambda st: st.get("distance_checks", 0) + st.get("two_opt_evals", 0),
              (lambda r, o=hk: "length=%d, %.4f of optimum" % (r[0], r[0] / o[0])) if hk else None)
        if n <= 11:
            R.run("H", "H3_tour_exact", "brute-tour", "pool@" + start, n, "",
                  lambda st, dl: H.brute_tour(pts, st, dl), "tours", lambda r: "length=%d" % r[0])
    for n in [6, 7, 8, 9, 10, 11]:
        if R.quick and n > 8:
            break
        pts = pool.pool_sites(ds, n, start)
        R.run("H", "H3b_tour_brute", "brute-tour", "pool@" + start, n, "",
              lambda st, dl: H.brute_tour(pts, st, dl), "tours", lambda r: "length=%d" % r[0])
    lstart = pool.sample(ds, "L", 1, S)[0]
    for n in sizes([62, 125, 250, 500, 1000, 2000], R.quick, 3):
        pts = pool.pool_sites(ds, n, lstart)
        nn = R.run("H", "H3c_tour_heuristic", "nearest-neighbour", "pool@" + lstart, n, "",
                   lambda st, dl: H.nearest_neighbour(pts, st), "distance_checks", lambda r: "length=%d" % r[0])
        R.run("H", "H3c_tour_heuristic", "nn+2opt", "pool@" + lstart, n, "",
              lambda st, dl: H.nn_two_opt(pts, st, dl), lambda st: st.get("distance_checks", 0) + st.get("two_opt_evals", 0),
              (lambda r, o=nn: "length=%d, %.4f of plain NN" % (r[0], r[0] / o[0])) if nn else None)
    # H4: vertex cover. Real sensor graphs are solved by the reduction rules alone, so the
    # exponential behaviour is measured on random graphs (average degree 3, seed s).
    for n in sizes([10, 14, 20, 28, 40, 56], R.quick, 3):
        rng = random.Random(S * 7919 + n)
        edges = set()
        while len(edges) < int(1.5 * n):
            u, v = rng.randrange(n), rng.randrange(n)
            if u != v:
                edges.add((min(u, v), max(u, v)))
        edges = sorted(edges)
        opt = R.run("H", "H4_cover_random", "bounded-search", "random deg 3", n, len(edges),
                    lambda st, dl: H.min_cover(n, edges, st, dl), "search_nodes", lambda r: "cover=%d" % len(r))
        k = len(opt) if opt else None
        if k is not None:
            R.run("H", "H4_cover_random", "brute-cover", "random deg 3", n, len(edges),
                  lambda st, dl: H.brute_cover(n, edges, k, st, dl), "subsets", lambda r: "cover=%d" % len(r))
            R.run("H", "H4_cover_random", "2-approx", "random deg 3", n, len(edges),
                  lambda st, dl: H.cover_2approx(n, edges, st), "edge_checks",
                  lambda r, kk=k: "cover=%d, %.3fx optimum" % (len(r), len(r) / kk))
    for cid in SL.picks(ds, S)["cover_cases"]:
        c = ds.case(cid)
        R.run("H", "H4b_cover_real", "bounded-search", cid, c.sensor_nodes, len(c.sensor_edges),
              lambda st, dl: H.cover_bounded(c.sensor_nodes, c.sensor_edges, c.sensor_k, st, dl), "search_nodes",
              lambda r, cc=c: "k=%d, cover=%s" % (cc.sensor_k, len(r) if r is not None else "none"))


def exp_I(ds, R):
    start = pool.sample(ds, "S", 1, S)[0]
    for n in sizes([125, 250, 500, 1000, 2000, 3900], R.quick, 3):
        pts = pool.pool_sites(ds, n, start)
        R.run("I", "I1_closest_scaling", "closest-dc", "pool@" + start, n, "",
              lambda st, dl: I.closest_pair_dc(pts, st, st), lambda st: st.get("distance_checks", 0) + st.get("comparisons", 0),
              lambda r: "d2=%d" % r[0])
        R.run("I", "I1_closest_scaling", "closest-brute", "pool@" + start, n, "",
              lambda st, dl: I.closest_pair_brute(pts, st), "distance_checks", lambda r: "d2=%d" % r[0])
    cr = pool.pool_crates(ds, 10 ** 6, start)
    X, Y = I.serial_numbers(cr)
    for d in sizes([128, 256, 512, 1024, 2048, 4096, 8192], R.quick, 3):
        x, y = X[:d], Y[:d]
        R.run("I", "I2_multiply_scaling", "karatsuba", "serials", d, d,
              lambda st, dl: I.karatsuba(x, y, st), "digit_mults", lambda r: "digits=%d" % len(r))
        R.run("I", "I2_multiply_scaling", "schoolbook", "serials", d, d,
              lambda st, dl: I.schoolbook(x, y, st), "digit_mults", lambda r: "digits=%d" % len(r))


def exp_R(ds, R):
    """Round 2 experiments (prediction_log.md, Round 2)."""
    # B3: corridor networks - Bellman-Ford's round count grows with the hop depth
    for V in sizes([250, 500, 1000, 2000, 4000, 8000], R.quick, 3):
        V_, roads, pen = pool.corridor_network(V, S)
        adj = B.build_graph(V_, roads, pen)
        d = R.run("B", "B3_route_corridor", "dijkstra-heap", "corridor", V, len(roads),
                  lambda st, dl: B.dijkstra(adj, 0, st, dl), lambda st: st.get("relaxations", 0) + st.get("queue_ops", 0))
        R.run("B", "B3_route_corridor", "bellman-ford", "corridor", V, len(roads),
              lambda st, dl: B.bellman_ford(adj, 0, st, dl), "relaxations",
              (lambda r, dd=d: "agrees with Dijkstra: %s" % (r[0] == dd[0])) if d else None)
    # H4c: vertex cover on denser random graphs (average degree 6)
    for n in sizes([16, 20, 24, 30, 36, 44, 54], R.quick, 3):
        rng = random.Random(S * 104729 + n)
        edges = set()
        while len(edges) < 3 * n:
            u, v = rng.randrange(n), rng.randrange(n)
            if u != v:
                edges.add((min(u, v), max(u, v)))
        edges = sorted(edges)
        opt = R.run("H", "H4c_cover_dense", "bounded-search", "random deg 6", n, len(edges),
                    lambda st, dl: H.min_cover(n, edges, st, dl), "search_nodes", lambda r: "cover=%d" % len(r))
        k = len(opt) if opt else None
        if k is not None:
            R.run("H", "H4c_cover_dense", "brute-cover", "random deg 6", n, len(edges),
                  lambda st, dl: H.brute_cover(n, edges, k, st, dl), "subsets", lambda r: "cover=%d" % len(r))
            R.run("H", "H4c_cover_dense", "2-approx", "random deg 6", n, len(edges),
                  lambda st, dl: H.cover_2approx(n, edges, st), "edge_checks",
                  lambda r, kk=k: "cover=%d, %.3fx optimum" % (len(r), len(r) / kk))
    # G2b: drum cutting with non-concave (noisy proportional) prices
    for L in sizes([64, 128, 256, 512, 1024, 2048, 4096], R.quick, 3):
        rng = random.Random(S * 7 + L)
        pr = [max(1, round(10 * j * rng.uniform(0.7, 1.3))) for j in range(1, L + 1)]
        opt = R.run("G", "G2b_drum_noisy", "drum-dp", "noisy proportional", L, "",
                    lambda st, dl: G.drum_dp(pr, L, st, dl), "cells", lambda r: "price=%d" % r[0])
        R.run("G", "G2b_drum_noisy", "drum-greedy", "noisy proportional", L, "",
              lambda st, dl: G.drum_greedy(pr, L, st), "items_examined",
              (lambda r, o=opt: "price=%d, %.4f of optimum" % (r[0], r[0] / o[0])) if opt else None)
    # I2b: Karatsuba cutoff sweep at d = 4096
    start = pool.sample(ds, "S", 1, S)[0]
    X, Y = I.serial_numbers(pool.pool_crates(ds, 10 ** 6, start))
    x, y = X[:4096], Y[:4096]
    old = I.CUTOFF
    try:
        for cut in ([4, 8, 16, 32, 64, 128, 256, 512] if not R.quick else [8, 32, 128]):
            I.CUTOFF = cut
            R.run("I", "I2b_karatsuba_cutoff", "karatsuba", "serials d=4096", cut, 4096,
                  lambda st, dl: I.karatsuba(x, y, st), "digit_mults", lambda r: "digits=%d" % len(r))
    finally:
        I.CUTOFF = old


ALL = {"A": exp_A, "B": exp_B, "C": exp_C, "D": exp_D, "E": exp_E, "F": exp_F, "G": exp_G, "H": exp_H, "I": exp_I,
       "R": exp_R}


def environment_text(ds):
    import numpy
    cpu, mem = platform.processor() or "unknown", "unknown"
    try:
        cpu = [l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")][0]
        mem = [l for l in open("/proc/meminfo") if l.startswith("MemTotal")][0].split()[1]
        mem = "%.1f GB" % (int(mem) / 1024 / 1024)
    except Exception:
        pass
    if os.name == "nt":  # Windows: processor name from the registry, memory from the kernel
        try:
            import winreg
            k = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0")
            cpu = winreg.QueryValueEx(k, "ProcessorNameString")[0].strip()
        except Exception:
            pass
        try:
            import ctypes

            class MS(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
            ms = MS()
            ms.dwLength = ctypes.sizeof(MS)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(ms))
            mem = "%.1f GB" % (ms.ullTotalPhys / 1024 ** 3)
        except Exception:
            pass
    return "\n".join([
        "date: %s" % time.strftime("%Y-%m-%d %H:%M:%S %z"),
        "cpu: %s (%d logical cores; experiments run single-threaded)" % (cpu, os.cpu_count() or 1),
        "memory: %s" % mem,
        "os: %s" % platform.platform(),
        "python: %s (%s)" % (platform.python_version(), platform.python_implementation()),
        "numpy (fits only): %s" % numpy.__version__,
        "data: %s, version %s, sha256 (20 tables) %s, %d cases" % (os.path.basename(str(ds.source)), ds.version or "group workbook",
                                                                  ds.checksum, len(ds.case_ids())),
        "timer: time.perf_counter; warm-up 1 run discarded; median of %d runs; IQR = Q3-Q1" % REPS,
        "memory: tracemalloc peak during one extra run (allocations beyond the prebuilt input)",
        "group seed s = %d; DNF limit %d s" % (S, DNF_S),
    ])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=default_data_path(ROOT))
    ap.add_argument("--out", default=os.path.join(ROOT, "results"))
    ap.add_argument("--modules", default="ABCDEFGHIR", help="R = Round 2 experiments")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--csv", default=None, help="output csv name (default results.csv)")
    args = ap.parse_args(argv)
    ds = load(args.data, cache_dir=os.path.join(ROOT, ".cache"))
    os.makedirs(args.out, exist_ok=True)
    out_csv = os.path.join(args.out, args.csv or ("results_quick.csv" if args.quick else "results.csv"))
    env = environment_text(ds)
    print(env)
    with open(os.path.join(args.out, "environment.txt"), "w") as f:
        f.write(env + "\n")
    R = Runner(out_csv, args.quick)
    t0 = time.time()
    for m in args.modules:
        try:
            ALL[m](ds, R)
        except Exception as e:  # report honestly, keep going
            import traceback
            traceback.print_exc()
            R.fail(m, "module_%s" % m, "-", "-", "", "", "experiment crashed: %r" % e)
    print("experiments finished in %.1f s -> %s" % (time.time() - t0, out_csv))
    return 0


if __name__ == "__main__":
    sys.exit(main())
