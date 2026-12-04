"""Command-line interface for the LIFELINE relief-command engine.

  python run.py info      [--data DATA]
  python run.py module X  [--data DATA] --case 1-07        (X in A..I)
  python run.py campaign  [--data DATA] --case 1-40 --case 4-48 ...
  python run.py samples   [--data DATA]                    (sample outputs of every module)
  python run.py all       [--data DATA] [--quick]          (samples + campaign + experiments + plots)

DATA is the master-dataset CSV folder (default data/master_v1, release
master_release_v1) or, for comparison only, our Iteration 1 cases.xlsx.
Without --case, every command uses the cases chosen from the group-seed
samples by lifeline/selection.py.
"""
import argparse
import csv
import os
import sys
import time

from .loader import load, default_data_path, verify_checksums
from .validation import InvalidInput
from .modules import (a_inventory as A, b_routes as B, c_windows as C, d_queue as D, e_radio as E,
                      f_network as F, g_chains as G, h_hard as H, i_nearest as I)
from . import campaign as CP
from . import pool
from . import selection as SL

GROUP_SEED = SL.GROUP_SEED
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def _short(seq, k=12):
    seq = list(seq)
    if len(seq) <= k:
        return str(seq)
    return "[" + ", ".join(map(str, seq[:k])) + ", ... (%d total)]" % len(seq)


def module_report(case, letter):
    L = []
    a = L.append
    a("Module %s on case %s (tier %s, scenario %d)" % (letter, case.case_id, case.tier, case.scenario))
    if letter == "A":
        r = A.load_truck(case.crates, case.capacity, None, "dp")
        g = A.load_truck(case.crates, case.capacity, None, "greedy")
        a("  crates %d, capacity %d" % (len(case.crates), case.capacity))
        a("  knapsack DP : value %d, weight %d, crates %s" % (r.value, r.weight, _short(r.chosen)))
        a("  greedy ratio: value %d, weight %d (%.1f%% of optimum)" % (g.value, g.weight, 100.0 * g.value / max(1, r.value)))
        if case.claims:
            a("  claim cargo_opt %d -> %s" % (case.claims["cargo_opt"], "MATCH" if case.claims["cargo_opt"] == r.value else "MISMATCH"))
    elif letter == "B":
        for t in case.targets:
            rr = B.plan_route(case.V, case.roads, case.penalty, 0, t)
            if not rr.ok:
                a("  target %d: no route" % t)
            else:
                a("  target %d: cheapest cost %d via %s; fewest roads cost %d via %s"
                  % (t, rr.cost, _short(rr.path), rr.bfs_cost, _short(rr.bfs_path)))
        rr = B.plan_route(case.V, case.roads, case.penalty, 0, case.targets[0], closed=case.all_wave_roads())
        a("  with ALL waves closed: %d of %d locations reachable; target %d %s"
          % (len(rr.reachable), case.V, case.targets[0], ("cost %d" % rr.cost) if rr.ok else "UNREACHABLE"))
    elif letter == "C":
        c = C.earliest_finish(case.windows)
        v = C.weighted_dp(case.windows)
        g = C.greedy_value(case.windows)
        a("  windows %d" % len(case.windows))
        a("  most windows (earliest finish): %d -> %s" % (c.count, _short(c.chosen)))
        a("  most value (weighted DP)      : %d with %d windows -> %s" % (v.value, v.count, _short(v.chosen)))
        a("  value-greedy baseline          : %d (%.1f%%)" % (g.value, 100.0 * g.value / max(1, v.value)))
        if case.claims:
            a("  claims count %d value %d -> %s" % (case.claims["window_count_opt"], case.claims["window_value_opt"],
              "MATCH" if (case.claims["window_count_opt"], case.claims["window_value_opt"]) == (c.count, v.value) else "MISMATCH"))
    elif letter == "D":
        q = D.run_heap(case.alarms)
        s = q.summary(case.alarms)
        a("  alarms %d; first releases (tick, alarm_id): %s" % (len(case.alarms), q.releases[:10]))
        a("  mean wait %.2f, max wait %d, max backlog %d, last tick %s" % (s["mean_wait"], s["max_wait"], s["max_backlog"], s["last_tick"]))
    elif letter == "E":
        for no, p, cnt in case.patterns:
            pos = E.kmp_search(case.log, p)
            a("  pattern %d (len %d): %d occurrences %s (stored count %d)" % (no, len(p), len(pos), _short(pos, 8), cnt))
        d, sc = E.edit_distance(case.report_a, case.report_b)
        a("  edit distance %d (edit_bound %d); script: %s" % (d, case.edit_bound, " ".join("%s%d" % (o, i) for o, i, j in sc if o != "M")))
        code, bits = E.huffman(case.log)
        a("  Huffman: %d bits vs fixed 6-bit %d bits (%.1f%%), %d distinct symbols" % (bits, 6 * len(case.log), 100.0 * bits / (6 * len(case.log)), len(code)))
    elif letter == "F":
        k = F.kruskal(case.V, case.roads, case.penalty)
        p = F.prim_heap(case.V, case.roads, case.penalty)
        a("  Kruskal: %d roads, cable %d (Prim %d)" % (len(k.roads), k.cost, p.cost))
        k2 = F.kruskal(case.V, case.roads, case.penalty, closed=case.all_wave_roads())
        a("  all waves closed: links %d of %d locations, cable %d" % (k2.covered, case.V, k2.cost))
    elif letter == "G":
        c, expr = G.matrix_chain_dp(case.dims)
        l2r, _ = G.left_to_right(case.dims)
        a("  chain of %d matrices: optimum %d, left-to-right %d (%.2fx)" % (len(case.dims) - 1, c, l2r, l2r / c))
        a("  bracketing: %s" % (expr if len(expr) < 200 else expr[:200] + "..."))
        best, pieces = G.drum_dp(case.drum_prices)
        gb, _ = G.drum_greedy(case.drum_prices)
        a("  drum L=%d: best price %d with pieces %s; greedy %d" % (len(case.drum_prices), best, _short(pieces), gb))
        if case.claims:
            a("  claim drum_opt %d -> %s" % (case.claims["drum_opt"], "MATCH" if case.claims["drum_opt"] == best else "MISMATCH"))
    elif letter == "H":
        s = H.dpll(case.safety_vars, case.safety_rules)
        a("  safety: %d switches, %d rules -> %s" % (case.safety_vars, len(case.safety_rules),
          "satisfiable, ON = %s" % _short([v for v in sorted(s) if s[v]]) if s else "NO satisfying assignment"))
        sel = H.subset_sum_dp(case.rations, case.rations_target)
        a("  rations: target %d -> %s" % (case.rations_target, ("items %s" % _short(sel)) if sel is not None else "none"))
        L_, o, how = H.solve_tour(case.sites)
        a("  tour over %d sites: length %d by %s (planted %d)" % (len(case.sites), L_, how, case.tour_length))
        cv = H.cover_bounded(case.sensor_nodes, case.sensor_edges, case.sensor_k)
        a("  sensors: k=%d -> %s; 2-approx gives %d nodes" % (case.sensor_k, ("cover of %d: %s" % (len(cv), _short(cv))) if cv is not None else "none",
          len(H.cover_2approx(case.sensor_nodes, case.sensor_edges))))
    elif letter == "I":
        d2, i, j = I.closest_pair_dc(case.sites)
        a("  closest sites: %d %s and %d %s, squared distance %d" % (i, case.sites[i], j, case.sites[j], d2))
        x, y = I.serial_numbers(case.crates)
        p = I.karatsuba(x, y)
        a("  serial product: %d-digit x %d-digit = %d digits, starts %s..., ends ...%s" % (len(x), len(y), len(p), p[:20], p[-20:]))
    else:
        raise SystemExit("unknown module %s" % letter)
    return "\n".join(L)


def cmd_info(ds):
    src = str(ds.source)
    if os.path.abspath(src).startswith(ROOT + os.sep):
        src = os.path.relpath(src, ROOT)
    print("data source : %s" % src)
    print("version     : %s" % (ds.version or "n/a (group workbook)"))
    print("sha256      : %s (all 20 tables, concatenated in name order)" % ds.checksum)
    chk = verify_checksums(ds.source)
    if chk is not None:
        bad = [n for n, ok in chk if not ok]
        print("CHECKSUMS.txt: %d of %d files match%s" % (len(chk) - len(bad), len(chk), ("; MISMATCH: %s" % bad) if bad else ""))
    print("cases       : %d" % len(ds.case_ids()))
    for t in "SMLX":
        print("tier %s: %4d cases; sample(N=%d, s=%d) = %s" % (t, len(ds.case_ids(t)), SL.SAMPLE_N[t], GROUP_SEED,
                                                            _short(pool.sample(ds, t, SL.SAMPLE_N[t], GROUP_SEED), 8)))
    for k, v in SL.picks(ds).items():
        print("  %-15s %s" % (k, v))


def cmd_campaign(ds, cases, outdir):
    os.makedirs(outdir, exist_ok=True)
    rows = []
    for cid in cases:
        c = ds.case(cid)
        t = time.perf_counter()
        days = CP.run_campaign(c)
        txt = CP.render(c, days)
        print(txt)
        print("(campaign %s finished in %.2f s)\n" % (cid, time.perf_counter() - t))
        with open(os.path.join(outdir, "campaign_%s.txt" % cid), "w") as f:
            f.write(txt + "\n")
        rows += CP.summary_rows(c, days)
    with open(os.path.join(outdir, "campaign_summary.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return rows


def cmd_samples(ds, outdir, cases=None):
    os.makedirs(outdir, exist_ok=True)
    for cid in (cases or SL.picks(ds)["module_samples"]):
        c = ds.case(cid)
        txt = "\n\n".join(module_report(c, L) for L in "ABCDEFGHI")
        with open(os.path.join(outdir, "modules_%s.txt" % cid), "w") as f:
            f.write(txt + "\n")
        print(txt + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="run.py", description="LIFELINE relief-command engine")
    ap.add_argument("command", choices=["info", "module", "campaign", "samples", "all"])
    ap.add_argument("module", nargs="?", help="module letter A..I (for 'module')")
    ap.add_argument("--data", default=default_data_path(ROOT))
    ap.add_argument("--case", action="append", help="case_id (repeatable)")
    ap.add_argument("--out", default=os.path.join(ROOT, "results"))
    ap.add_argument("--quick", action="store_true", help="experiments with fewer sizes (smoke run)")
    args = ap.parse_args(argv)
    try:
        ds = load(args.data, cache_dir=os.path.join(ROOT, ".cache"))
    except Exception as e:
        print("cannot load data: %s" % e, file=sys.stderr)
        return 2
    try:
        if args.command == "info":
            cmd_info(ds)
        elif args.command == "module":
            if not args.module or args.module.upper() not in "ABCDEFGHI":
                print("give a module letter A..I", file=sys.stderr)
                return 2
            for cid in (args.case or [SL.samples(ds)["S"][0]]):
                print(module_report(ds.case(cid), args.module.upper()))
        elif args.command == "campaign":
            cmd_campaign(ds, args.case or SL.picks(ds)["campaign"], os.path.join(args.out, "campaign"))
        elif args.command == "samples":
            cmd_samples(ds, os.path.join(args.out, "sample_outputs"))
        elif args.command == "all":
            cmd_info(ds)
            cmd_samples(ds, os.path.join(args.out, "sample_outputs"))
            cmd_campaign(ds, SL.picks(ds)["campaign"], os.path.join(args.out, "campaign"))
            sys.path.insert(0, os.path.join(ROOT, "experiments"))
            import run_experiments
            import make_plots
            run_experiments.main(["--data", args.data, "--out", args.out] + (["--quick"] if args.quick else []))
            make_plots.main(["--out", args.out, "--csv", "results_quick.csv" if args.quick else "results.csv"])
    except KeyError as e:
        print("unknown case: %s" % e, file=sys.stderr)
        return 2
    except InvalidInput as e:
        print("invalid input: %s" % e, file=sys.stderr)
        return 3
    return 0
