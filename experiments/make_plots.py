#!/usr/bin/env python3
"""Growth fits, plots and comparison tables from results/results.csv.

Fits (Section 7.3, "Growth"):
  * polynomial algorithms: least squares of log2(time) on log2(size) -> slope b,
  * exponential algorithms: least squares of log2(time) on size -> base 2^b,
  each with a 95% confidence interval (Student t, n-2 degrees of freedom), R^2 and the
  relative error of a leave-last-out prediction (fit on all sizes but the largest,
  predict the largest, compare with the measurement). The same fits are done on the
  operation counts. A fit with fewer than 5 sizes is reported but flagged: no growth
  claim rests on it.
  DNF sizes get a predicted time from the fit of the finished sizes.

numpy/scipy/matplotlib are used here only for fitting and plotting, never inside an
algorithm being evaluated.
"""
import argparse
import csv
import math
import os
from collections import OrderedDict, defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy import stats as sst  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

MULTI_INSTANCE = {"A3_sort_dock_order"}

EXPONENTIAL = {("A2_knapsack_exact", "exhaustive"), ("C2_windows_exact", "exhaustive"),
               ("H1_sat", "brute-sat"), ("H2_subset_exact", "brute-subset"),
               ("H3_tour_exact", "held-karp"), ("H3_tour_exact", "brute-tour"), ("H3b_tour_brute", "brute-tour"),
               ("H4_cover_random", "bounded-search"), ("H4_cover_random", "brute-cover"),
               ("H4c_cover_dense", "bounded-search"), ("H4c_cover_dense", "brute-cover")}

THEORY = {
    ("A1_knapsack_scaling", "knapsack-dp"): "O(nW), W~n -> 2",
    ("A1_knapsack_scaling", "greedy-ratio"): "O(n log n) -> ~1.1",
    ("A2_knapsack_exact", "exhaustive"): "O(2^n) -> base 2",
    ("A3_sort_dock_order", "merge-sort"): "O(n log n) -> ~1.1",
    ("A3_sort_dock_order", "quicksort-first-pivot"): "dock order O(n^2) -> 2",
    ("B1_route_scaling", "dijkstra-heap"): "O((V+E) log V) -> ~1.1",
    ("B1_route_scaling", "bellman-ford"): "O(VE) worst; rounds*E",
    ("B1_route_scaling", "bfs"): "O(V+E) -> 1",
    ("C1_windows_scaling", "earliest-finish"): "O(n log n) -> ~1.1",
    ("C1_windows_scaling", "weighted-dp"): "O(n log n) -> ~1.1",
    ("C1_windows_scaling", "greedy-value"): "O(n log n + nk)",
    ("C2_windows_exact", "exhaustive"): "O(2^n) worst",
    ("D1_queue_scaling", "binary-heap"): "O(n log n) -> ~1.1",
    ("D1_queue_scaling", "linear-scan"): "O(n * backlog) -> 2",
    ("E1_search_scaling", "kmp"): "O(n+m) -> 1",
    ("E1_search_scaling", "naive"): "O(nm) worst, ~n typical",
    ("E2_search_trap49", "kmp"): "O(n+m) -> 1",
    ("E2_search_trap49", "naive"): "O(nm), m fixed -> 1",
    ("E3_edit_scaling", "edit-dp"): "O(m^2) -> 2",
    ("E4_huffman_scaling", "huffman"): "O(n + k log k) -> 1",
    ("E4_huffman_scaling", "fixed-6bit"): "O(n) -> 1",
    ("F1_mst_scaling", "kruskal-uf"): "O(E log E) -> ~1.1",
    ("F1_mst_scaling", "prim-heap"): "O(E log V) -> ~1.1",
    ("F2_mst_dense", "kruskal-uf"): "E~V^2: O(V^2 log V) -> ~2.2",
    ("F2_mst_dense", "prim-heap"): "E~V^2: O(V^2 log V) -> ~2.2",
    ("G1_chain_scaling", "chain-dp"): "O(n^3) -> 3",
    ("G1_chain_scaling", "left-to-right"): "O(n) -> 1",
    ("G2_drum_scaling", "drum-dp"): "O(L^2) -> 2",
    ("G2_drum_scaling", "drum-greedy"): "O(L log L) -> ~1.1",
    ("H1_sat", "dpll"): "exponential worst",
    ("H1_sat", "brute-sat"): "O(2^n m) worst",
    ("H2_subset_exact", "brute-subset"): "O(2^n) worst",
    ("H2_subset_exact", "subset-dp"): "O(nT)",
    ("H2_subset_scaling", "subset-dp"): "O(nT), T~n -> 2",
    ("H3_tour_exact", "held-karp"): "O(n^2 2^n)",
    ("H3_tour_exact", "brute-tour"): "O(n!)",
    ("H3_tour_exact", "nn+2opt"): "O(n^2) per pass",
    ("H3b_tour_brute", "brute-tour"): "O(n!)",
    ("H3c_tour_heuristic", "nearest-neighbour"): "O(n^2) -> 2",
    ("H3c_tour_heuristic", "nn+2opt"): "O(n^2) per pass",
    ("H4_cover_random", "bounded-search"): "O(2^k m)",
    ("H4_cover_random", "brute-cover"): "O(C(n,k) m)",
    ("H4_cover_random", "2-approx"): "O(m) -> 1",
    ("B3_route_corridor", "dijkstra-heap"): "O((V+E) log V) -> ~1.1",
    ("B3_route_corridor", "bellman-ford"): "rounds ~ V: O(VE) -> 2",
    ("G2b_drum_noisy", "drum-dp"): "O(L^2) -> 2",
    ("G2b_drum_noisy", "drum-greedy"): "O(L log L) -> ~1.1",
    ("H4c_cover_dense", "bounded-search"): "O(2^k m)",
    ("H4c_cover_dense", "brute-cover"): "O(C(n,k) m)",
    ("H4c_cover_dense", "2-approx"): "O(m) -> 1",
    ("I1_closest_scaling", "closest-dc"): "O(n log n) -> ~1.1",
    ("I1_closest_scaling", "closest-brute"): "O(n^2) -> 2",
    ("I2_multiply_scaling", "karatsuba"): "O(d^1.585) -> 1.585",
    ("I2_multiply_scaling", "schoolbook"): "O(d^2) -> 2",
}

TITLES = OrderedDict([
    ("A1_knapsack_scaling", ("A1", "Knapsack DP vs value-per-kg greedy, pooled crates (W = 40% of weight)", "crates n")),
    ("A2_knapsack_exact", ("A2", "Knapsack: exhaustive search vs DP on small pools", "crates n")),
    ("A3_sort_dock_order", ("A3", "Dock-order trap (case no. 46, master sample): merge sort vs first-pivot quicksort", "crates n")),
    ("B1_route_scaling", ("B1", "Routes on synthetic connected networks (E ~ 2V)", "locations V")),
    ("B3_route_corridor", ("B3", "Routes on corridor networks (path + V/50 local detours) - Round 2", "locations V")),
    ("C1_windows_scaling", ("C1", "Rescue windows, pooled (shifted by 1440 min per case)", "windows n")),
    ("C2_windows_exact", ("C2", "Rescue windows: exhaustive vs weighted DP", "windows n")),
    ("D1_queue_scaling", ("D1", "Alarm queue: binary heap vs linear scan, pooled alarms", "alarms n")),
    ("E1_search_scaling", ("E1", "Phrase search on the pooled log (pattern length 12)", "log symbols n")),
    ("E2_search_trap49", ("E2", "Phrase search on the near-miss trap (case no. 49, master sample, pattern length 40)", "log symbols n")),
    ("E3_edit_scaling", ("E3", "Edit distance DP on pooled reports (|a| = |b| = m)", "report length m")),
    ("E4_huffman_scaling", ("E4", "Huffman vs fixed 6-bit code on the pooled log", "log symbols n")),
    ("F1_mst_scaling", ("F1", "Cable layout on sparse synthetic networks (E ~ 2V)", "locations V")),
    ("F2_mst_dense", ("F2", "Cable layout on dense synthetic networks (E ~ V^2/4)", "locations V")),
    ("G1_chain_scaling", ("G1", "Matrix chain: interval DP vs left-to-right", "matrices n")),
    ("G2_drum_scaling", ("G2", "Drum cutting: DP vs best-ratio greedy", "drum length L")),
    ("G2b_drum_noisy", ("G2b", "Drum cutting with non-concave (noisy proportional) prices - Round 2", "drum length L")),
    ("H1_sat", ("H1", "Safety rules (3-SAT) on real cases: DPLL vs brute force", "switches n")),
    ("H2_subset_exact", ("H2", "Rations (subset sum): brute force vs DP", "items n")),
    ("H2_subset_scaling", ("H2b", "Rations: subset-sum DP scaling (T = sum/2 + 1)", "items n")),
    ("H3_tour_exact", ("H3", "Tours: Held-Karp, brute force, NN + 2-opt on small pools", "sites n")),
    ("H3c_tour_heuristic", ("H3c", "Tours on pooled sites: nearest neighbour vs NN + 2-opt", "sites n")),
    ("H4_cover_random", ("H4", "Sensor cover on random graphs (avg degree 3)", "nodes n")),
    ("H4c_cover_dense", ("H4c", "Sensor cover on denser random graphs (avg degree 6) - Round 2", "nodes n")),
    ("I1_closest_scaling", ("I1", "Closest sites: divide and conquer vs brute force, pooled sites", "sites n")),
    ("I2_multiply_scaling", ("I2", "Serial products: Karatsuba vs schoolbook", "digits d")),
])


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def load_rows(path):
    return list(csv.DictReader(open(path)))


def fit(xs, ys, exponential):
    """Returns dict(b, lo, hi, r2, n, a) for log2(y) = a + b*X with X = x or log2(x)."""
    X = np.array(xs, float) if exponential else np.log2(np.array(xs, float))
    Y = np.log2(np.array(ys, float))
    n = len(X)
    if n < 3 or np.ptp(X) == 0:
        return None
    b, a = np.polyfit(X, Y, 1)
    pred = a + b * X
    ssr = float(np.sum((Y - pred) ** 2))
    sst_ = float(np.sum((Y - Y.mean()) ** 2))
    r2 = 1 - ssr / sst_ if sst_ > 0 else 1.0
    se = math.sqrt(ssr / (n - 2) / float(np.sum((X - X.mean()) ** 2))) if n > 2 else float("nan")
    t = sst.t.ppf(0.975, n - 2)
    return dict(a=a, b=b, lo=b - t * se, hi=b + t * se, r2=r2, n=n)


def predict(f, x, exponential):
    X = x if exponential else math.log2(x)
    return 2 ** (f["a"] + f["b"] * X)


def series(rows, exp):
    out = OrderedDict()
    for r in rows:
        if r["experiment"] != exp:
            continue
        out.setdefault(r["algorithm"], []).append(r)
    return out


def scaling_fits(rows):
    res = []
    for exp in TITLES:
        for alg, rs in series(rows, exp).items():
            ok = [r for r in rs if r["status"] == "OK" and num(r["time_s"]) and num(r["time_s"]) > 0]
            # one row per size (A3 has two instances: fit each)
            groups = defaultdict(list)
            for r in ok:  # only A3 has two instances per size; elsewhere the instance may change with size
                groups[r["instance"] if exp in MULTI_INSTANCE else "all"].append(r)
            for inst, g in groups.items():
                g = sorted(g, key=lambda r: num(r["size"]))
                xs = [num(r["size"]) for r in g]
                if len(set(xs)) != len(xs):
                    continue
                ts = [num(r["time_s"]) for r in g]
                ops = [num(r["ops"]) for r in g]
                ex = (exp, alg) in EXPONENTIAL
                ft = fit(xs, ts, ex)
                if ft is None:
                    continue
                rec = dict(experiment=exp, algorithm=alg, instance=inst, model="semi-log (exponential)" if ex else "log-log (power)",
                           sizes=len(xs), size_min=int(xs[0]), size_max=int(xs[-1]), theory=THEORY.get((exp, alg), ""))
                if ex:
                    rec.update(time_estimate="base %.3f" % 2 ** ft["b"], time_ci="[%.3f, %.3f]" % (2 ** ft["lo"], 2 ** ft["hi"]))
                else:
                    rec.update(time_estimate="slope %.3f" % ft["b"], time_ci="[%.3f, %.3f]" % (ft["lo"], ft["hi"]))
                rec["time_r2"] = "%.4f" % ft["r2"]
                # leave-last-out prediction
                if len(xs) >= 4:
                    f2 = fit(xs[:-1], ts[:-1], ex)
                    p = predict(f2, xs[-1], ex)
                    rec["llo_pred_s"] = "%.4g" % p
                    rec["llo_meas_s"] = "%.4g" % ts[-1]
                    rec["llo_rel_err"] = "%.1f%%" % (100 * abs(p - ts[-1]) / ts[-1])
                else:
                    rec["llo_pred_s"] = rec["llo_meas_s"] = rec["llo_rel_err"] = ""
                if all(o and o > 0 for o in ops):
                    fo = fit(xs, ops, ex)
                    if fo:
                        rec["ops_estimate"] = ("base %.3f" % 2 ** fo["b"]) if ex else ("slope %.3f" % fo["b"])
                        rec["ops_ci"] = ("[%.3f, %.3f]" % (2 ** fo["lo"], 2 ** fo["hi"])) if ex else ("[%.3f, %.3f]" % (fo["lo"], fo["hi"]))
                        rec["ops_r2"] = "%.4f" % fo["r2"]
                rec["claim"] = "yes" if len(xs) >= 5 else "no (fewer than 5 sizes)"
                rec["_fit"] = ft
                rec["_ex"] = ex
                res.append(rec)
    return res


def dnf_predictions(rows, fits):
    out = []
    for r in rows:
        if r["status"] != "DNF":
            continue
        f = [x for x in fits if x["experiment"] == r["experiment"] and x["algorithm"] == r["algorithm"]]
        p = predict(f[0]["_fit"], num(r["size"]), f[0]["_ex"]) if f else None
        done = [num(x["size"]) for x in rows if x["experiment"] == r["experiment"] and x["algorithm"] == r["algorithm"] and x["status"] == "OK"]
        out.append(dict(experiment=r["experiment"], algorithm=r["algorithm"], instance=r["instance"], size=r["size"],
                        largest_finished=int(max(done)) if done else "", predicted_time_s=("%.4g" % p) if p else "n/a",
                        note=r["note"]))
    return out


def caption_for(exp, fits):
    tag, title, xl = TITLES[exp]
    parts = []
    for f in fits:
        if f["experiment"] == exp:
            parts.append("%s%s: %s (95%% CI %s, R^2 %s)" % (
                f["algorithm"], (" [" + f["instance"] + "]") if exp == "A3_sort_dock_order" else "",
                f["time_estimate"], f["time_ci"], f["time_r2"]))
    return "Figure %s. %s. Median of 5 runs, error bars = IQR, dashed lines = least-squares fits. %s." % (
        tag, title, "; ".join(parts))


def plot_scaling(rows, fits, outdir):
    caps = OrderedDict()
    markers = "osD^v<>p*h"
    for exp, (tag, title, xl) in TITLES.items():
        ser = series(rows, exp)
        if not ser:
            continue
        fig, ax = plt.subplots(figsize=(7.2, 4.6))
        k = 0
        anyexp = False
        for alg, rs in ser.items():
            groups = defaultdict(list)
            for r in rs:
                groups[r["instance"] if exp in MULTI_INSTANCE else "all"].append(r)
            for inst, g in groups.items():
                label = alg + ((" (" + inst + ")") if exp == "A3_sort_dock_order" else "")
                ok = sorted([r for r in g if r["status"] == "OK" and num(r["time_s"])], key=lambda r: num(r["size"]))
                if not ok:
                    continue
                xs = [num(r["size"]) for r in ok]
                ts = [num(r["time_s"]) for r in ok]
                iq = [num(r["time_iqr_s"]) or 0 for r in ok]
                line = ax.errorbar(xs, ts, yerr=[[min(i / 2, t * 0.9) for i, t in zip(iq, ts)], [i / 2 for i in iq]],
                                   marker=markers[k % len(markers)], linestyle="-", capsize=3, label=label)
                col = line[0].get_color()
                f = [x for x in fits if x["experiment"] == exp and x["algorithm"] == alg and x["instance"] == inst]
                if f:
                    ex = f[0]["_ex"]
                    anyexp = anyexp or ex
                    xx = np.linspace(min(xs), max(xs), 50) if ex else np.geomspace(min(xs), max(xs), 50)
                    ax.plot(xx, [predict(f[0]["_fit"], x, ex) for x in xx], linestyle="--", color=col, alpha=0.6,
                            label="fit %s: %s" % (alg, f[0]["time_estimate"]))
                dn = [r for r in g if r["status"] == "DNF"]
                for r in dn:
                    ax.axvline(num(r["size"]), color=col, linestyle=":", alpha=0.7)
                    ax.annotate("DNF %s n=%s" % (alg, r["size"]), (num(r["size"]), max(ts)), rotation=90, fontsize=7,
                                color=col, va="top", ha="right")
                k += 1
        is_exp = any((exp, alg) in EXPONENTIAL for alg in ser)
        if not is_exp:  # power laws are straight lines on log-log axes; exponentials on semi-log
            ax.set_xscale("log", base=2)
        ax.set_yscale("log")
        ax.set_xlabel("%s (input size)" % xl)
        ax.set_ylabel("time per run (s), median of 5")
        ax.set_title("%s: %s" % (tag, title), fontsize=9.5)
        ax.grid(True, which="both", alpha=0.25)
        ax.legend(fontsize=7, loc="upper left")
        cap = caption_for(exp, fits)
        caps[exp] = cap
        fig.tight_layout()
        fig.savefig(os.path.join(outdir, "%s.png" % exp), dpi=150)
        plt.close(fig)
    return caps


def note_val(note, key):
    import re
    m = re.search(r"(?:^|[ ,;])" + re.escape(key) + r"[= ]([0-9.]+)", note)
    return float(m.group(1)) if m else None


def quality_tables(rows):
    import re
    out = []

    def frac(r, pat):
        m = re.search(pat, r["note"])
        return float(m.group(1)) if m else None

    for exp, alg, pat, what in [
        ("A1_knapsack_scaling", "greedy-ratio", r"([0-9.]+) of optimum", "greedy value / DP value"),
        ("C1_windows_scaling", "greedy-value", r"([0-9.]+) of optimum", "value-greedy value / DP value"),
        ("G1_chain_scaling", "left-to-right", r"([0-9.]+)x optimum", "left-to-right cost / optimal cost"),
        ("G2_drum_scaling", "drum-greedy", r"([0-9.]+) of optimum", "greedy price / DP price"),
        ("H3_tour_exact", "nn+2opt", r"([0-9.]+) of optimum", "NN+2-opt length / optimal length"),
        ("H3c_tour_heuristic", "nn+2opt", r"([0-9.]+) of plain NN", "NN+2-opt length / NN length"),
        ("H4_cover_random", "2-approx", r"([0-9.]+)x optimum", "2-approx size / minimum size"),
        ("H4c_cover_dense", "2-approx", r"([0-9.]+)x optimum", "2-approx size / minimum size (dense)"),
        ("G2b_drum_noisy", "drum-greedy", r"([0-9.]+) of optimum", "greedy price / DP price (noisy prices)"),
        ("E4_huffman_scaling", "huffman", r"([0-9.]+) of 6-bit", "Huffman bits / 6-bit bits"),
    ]:
        for r in rows:
            if r["experiment"] == exp and r["algorithm"] == alg and r["status"] == "OK":
                v = frac(r, pat)
                if v is not None:
                    out.append(dict(experiment=exp, measure=what, instance=r["instance"], size=r["size"], value="%.4f" % v))
    for r in rows:
        if r["experiment"] in ("B2_trap48_quality", "E5_huffman_quality", "H4b_cover_real"):
            out.append(dict(experiment=r["experiment"], measure=r["algorithm"], instance=r["instance"], size=r["size"],
                            value=r["note"].split("; counts")[0]))
    return out


def plot_quality(rows, outdir, caps):
    import re
    # Q1: heuristic quality vs size
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    for exp, alg, pat, label in [
        ("A1_knapsack_scaling", "greedy-ratio", r"([0-9.]+) of optimum", "A greedy-ratio / knapsack-dp (value)"),
        ("C1_windows_scaling", "greedy-value", r"([0-9.]+) of optimum", "C greedy-value / weighted-dp (value)"),
        ("G2_drum_scaling", "drum-greedy", r"([0-9.]+) of optimum", "G drum-greedy / drum-dp (price, our data)"),
        ("G2b_drum_noisy", "drum-greedy", r"([0-9.]+) of optimum", "G drum-greedy / drum-dp (noisy prices)"),
        ("E4_huffman_scaling", "huffman", r"([0-9.]+) of 6-bit", "E huffman / fixed-6bit (bits)"),
    ]:
        pts = []
        for r in rows:
            if r["experiment"] == exp and r["algorithm"] == alg and r["status"] == "OK":
                m = re.search(pat, r["note"])
                if m:
                    pts.append((num(r["size"]), float(m.group(1))))
        if pts:
            pts.sort()
            ax.plot([p[0] for p in pts], [p[1] for p in pts], marker="o", label=label)
    ax.set_xscale("log", base=2)
    ax.set_xlabel("input size (crates, windows, drum length or log symbols)")
    ax.set_ylabel("ratio to the exact / reference result (unitless)")
    ax.set_ylim(0, 1.05)
    ax.axhline(1.0, color="grey", lw=0.8)
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8)
    ax.set_title("Q1: How much the simple baselines lose (1.0 = optimal or reference)", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, "Q1_baseline_quality.png"), dpi=150)
    plt.close(fig)
    caps["Q1"] = ("Figure Q1. Quality of the baselines relative to the exact method on identical inputs: value of greedy "
                  "loading and value-greedy windows relative to the DPs, greedy drum price relative to the DP, and "
                  "Huffman size relative to the fixed 6-bit code (lower is better for the last series).")
    # Q2: DPLL search nodes vs clause ratio (all cases)
    pts = [(num(r["size2"]) / num(r["size"]), num(r["ops"]), r["instance"]) for r in rows
           if r["experiment"] == "H1b_sat_all_cases" and r["status"] == "OK"]
    if pts:
        fig, ax = plt.subplots(figsize=(7.2, 4.2))
        ax.scatter([p[0] for p in pts], [p[1] for p in pts], label="dpll, one point per case")
        ax.axvline(4.27, color="red", linestyle="--", label="random 3-SAT threshold 4.27")
        ax.set_xlabel("rules per switch (m / n, unitless)")
        ax.set_ylabel("DPLL search nodes (count)")
        ax.set_yscale("log")
        ax.grid(True, alpha=0.3)
        ax.legend(fontsize=8)
        ax.set_title("Q2: DPLL effort on the 54 test-set safety-rule instances", fontsize=9.5)
        fig.tight_layout()
        fig.savefig(os.path.join(outdir, "Q2_dpll_vs_ratio.png"), dpi=150)
        plt.close(fig)
        caps["Q2"] = "Figure Q2. DPLL search nodes for the safety rules of every case against the rules-per-switch ratio."
    # Q3: operation counts, primary vs baseline, for the queue and closest pair (machine independent)
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    for exp, alg in [("D1_queue_scaling", "binary-heap"), ("D1_queue_scaling", "linear-scan"),
                     ("I1_closest_scaling", "closest-dc"), ("I1_closest_scaling", "closest-brute"),
                     ("E2_search_trap49", "kmp"), ("E2_search_trap49", "naive")]:
        pts = sorted((num(r["size"]), num(r["ops"])) for r in rows
                     if r["experiment"] == exp and r["algorithm"] == alg and r["status"] == "OK" and num(r["ops"]))
        if pts:
            ax.plot([p[0] for p in pts], [p[1] for p in pts], marker="o", label="%s %s" % (exp.split("_")[0], alg))
    ax.set_xscale("log", base=2)
    ax.set_yscale("log")
    ax.set_xlabel("input size n (alarms, sites or log symbols)")
    ax.set_ylabel("operations (count; see README for definitions)")
    ax.grid(True, which="both", alpha=0.25)
    ax.legend(fontsize=8)
    ax.set_title("Q3: Operation counts, primary vs baseline", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, "Q3_operation_counts.png"), dpi=150)
    plt.close(fig)
    caps["Q3"] = ("Figure Q3. Machine-independent operation counts: queue comparisons+moves (D1), distance checks "
                  "(I1) and character comparisons on the near-miss trap (E2).")


def plot_cutoff(rows, outdir, caps):
    pts = sorted((num(r["size"]), num(r["time_s"]), num(r["time_iqr_s"]) or 0) for r in rows
                 if r["experiment"] == "I2b_karatsuba_cutoff" and r["status"] == "OK")
    if not pts:
        return
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    ax.errorbar([p[0] for p in pts], [p[1] for p in pts], yerr=[p[2] / 2 for p in pts], marker="o", capsize=3,
                label="karatsuba, d = 4096 digits")
    ax.set_xscale("log", base=2)
    ax.set_xlabel("schoolbook cutoff (digits)")
    ax.set_ylabel("time per product (s), median of 5")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(fontsize=8)
    ax.set_title("I2b: Karatsuba cutoff sweep (Round 2)", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, "I2b_karatsuba_cutoff.png"), dpi=150)
    plt.close(fig)
    best = min(pts, key=lambda p: p[1])
    caps["I2b"] = ("Figure I2b. Karatsuba time for two 4096-digit serial numbers against the cutoff below which "
                   "schoolbook multiplication is used; fastest at cutoff %d (%.3f s)." % (best[0], best[1]))


def comparison_table(rows):
    pairs = [
        ("A1_knapsack_scaling", "knapsack-dp", "greedy-ratio"), ("A2_knapsack_exact", "knapsack-dp", "exhaustive"),
        ("A3_sort_dock_order", "merge-sort", "quicksort-first-pivot"),
        ("B1_route_scaling", "dijkstra-heap", "bellman-ford"), ("B3_route_corridor", "dijkstra-heap", "bellman-ford"),
        ("G2b_drum_noisy", "drum-dp", "drum-greedy"), ("H4c_cover_dense", "bounded-search", "brute-cover"), ("C1_windows_scaling", "weighted-dp", "greedy-value"),
        ("C2_windows_exact", "weighted-dp", "exhaustive"), ("D1_queue_scaling", "binary-heap", "linear-scan"),
        ("E1_search_scaling", "kmp", "naive"), ("E2_search_trap49", "kmp", "naive"),
        ("E4_huffman_scaling", "huffman", "fixed-6bit"), ("F1_mst_scaling", "kruskal-uf", "prim-heap"),
        ("F2_mst_dense", "kruskal-uf", "prim-heap"), ("G1_chain_scaling", "chain-dp", "left-to-right"),
        ("G2_drum_scaling", "drum-dp", "drum-greedy"), ("H1_sat", "dpll", "brute-sat"),
        ("H2_subset_exact", "subset-dp", "brute-subset"), ("H3_tour_exact", "held-karp", "brute-tour"),
        ("H3c_tour_heuristic", "nn+2opt", "nearest-neighbour"), ("H4_cover_random", "bounded-search", "brute-cover"),
        ("I1_closest_scaling", "closest-dc", "closest-brute"), ("I2_multiply_scaling", "karatsuba", "schoolbook"),
    ]
    out = []
    for exp, p, b in pairs:
        insts = sorted({r["instance"] for r in rows if r["experiment"] == exp})
        for inst in insts:
            P = {num(r["size"]): r for r in rows if r["experiment"] == exp and r["algorithm"] == p and r["instance"] == inst and r["status"] == "OK"}
            Bs = {num(r["size"]): r for r in rows if r["experiment"] == exp and r["algorithm"] == b and r["instance"] == inst and r["status"] == "OK"}
            common = sorted(set(P) & set(Bs))
            if not common:
                continue
            s = common[-1]
            tp, tb = num(P[s]["time_s"]), num(Bs[s]["time_s"])
            cross = None
            for x in common:
                if num(P[x]["time_s"]) < num(Bs[x]["time_s"]):
                    cross = x
                    break
            out.append(dict(experiment=exp, instance=inst, primary=p, baseline=b, largest_common_size=int(s),
                            primary_time_s="%.4g" % tp, baseline_time_s="%.4g" % tb,
                            baseline_over_primary="%.2fx" % (tb / tp),
                            primary_faster_from=(int(cross) if cross is not None else "never in range"),
                            primary_note=P[s]["note"].split("; counts")[0], baseline_note=Bs[s]["note"].split("; counts")[0]))
    return out


def write_csv(path, rows):
    if not rows:
        return
    keys = [k for k in rows[0].keys() if not k.startswith("_")]
    for r in rows:
        for k in r:
            if k not in keys and not k.startswith("_"):
                keys.append(k)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def write_md(path, rows, title):
    if not rows:
        return
    keys = [k for k in rows[0].keys() if not k.startswith("_")]
    for r in rows:
        for k in r:
            if k not in keys and not k.startswith("_"):
                keys.append(k)
    with open(path, "w") as f:
        f.write("# %s\n\n| %s |\n|%s|\n" % (title, " | ".join(keys), "|".join("---" for _ in keys)))
        for r in rows:
            f.write("| %s |\n" % " | ".join(str(r.get(k, "")).replace("|", "/") for k in keys))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "results"))
    ap.add_argument("--csv", default="results.csv")
    args = ap.parse_args(argv)
    rows = load_rows(os.path.join(args.out, args.csv))
    pdir = os.path.join(args.out, "plots")
    tdir = os.path.join(args.out, "tables")
    os.makedirs(pdir, exist_ok=True)
    os.makedirs(tdir, exist_ok=True)
    fits = scaling_fits(rows)
    write_csv(os.path.join(tdir, "fits.csv"), fits)
    write_md(os.path.join(tdir, "fits.md"), fits, "Growth fits (time and operation counts)")
    dn = dnf_predictions(rows, fits)
    write_csv(os.path.join(tdir, "dnf_predictions.csv"), dn)
    write_md(os.path.join(tdir, "dnf_predictions.md"), dn, "DNF runs and predicted missing points")
    cmp_ = comparison_table(rows)
    write_csv(os.path.join(tdir, "comparison.csv"), cmp_)
    write_md(os.path.join(tdir, "comparison.md"), cmp_, "Primary vs baseline on identical inputs")
    q = quality_tables(rows)
    write_csv(os.path.join(tdir, "quality.csv"), q)
    write_md(os.path.join(tdir, "quality.md"), q, "Solution quality of baselines and heuristics")
    caps = plot_scaling(rows, fits, pdir)
    plot_quality(rows, pdir, caps)
    plot_cutoff(rows, pdir, caps)
    with open(os.path.join(pdir, "captions.md"), "w") as f:
        qnames = {"Q1": "Q1_baseline_quality", "Q2": "Q2_dpll_vs_ratio", "Q3": "Q3_operation_counts",
                  "I2b": "I2b_karatsuba_cutoff"}
        for k, v in caps.items():
            f.write("- `%s.png`: %s\n" % (qnames.get(k, k), v))
    print("wrote %d fits, %d comparisons, %d DNF predictions, %d plots" % (len(fits), len(cmp_), len(dn), len(caps)))
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
