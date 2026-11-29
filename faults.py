"""Deliberate faults for fault-injection testing (Section 7.2).

Each fault replaces one function of src/ with a subtly wrong copy. They are
activated only when the environment variable LIFELINE_FAULT names them
(see conftest.py); tests/fault_injection.py runs the suite once per fault
and checks that the suite FAILS every time.
"""
from lifeline import validation
from lifeline.core.heap import BinaryHeap
from lifeline.modules import a_inventory as A, b_routes as B, c_windows as C, d_queue as D
from lifeline.modules.c_windows import ScheduleResult, by_finish


def _touching_incompatible():
    """Wrong boundary: a window starting exactly when the last one finishes is rejected."""
    def earliest_finish(windows, stats=None, sort_stats=None):
        validation.check_windows(windows)
        chosen, last = [], None
        for w in by_finish(windows, sort_stats):
            if last is None or w.start > last:  # BUG: should be >=
                chosen.append(w)
                last = w.finish
        return ScheduleResult([w.id for w in chosen], len(chosen), sum(w.value for w in chosen), "earliest-finish")
    C.earliest_finish = earliest_finish


def _wrong_tie_rule():
    """Wrong tie rule: among equal priorities the LATER alarm is released first."""
    def run_heap(alarms, stats=None, deadline=None):
        validation.check_alarms(alarms)
        h = BinaryHeap()
        n, i, t, out, mb = len(alarms), 0, 0, [], 0
        while i < n or len(h):
            if not len(h) and alarms[i].tick > t:
                t = alarms[i].tick
            while i < n and alarms[i].tick <= t:
                a = alarms[i]
                h.push((-a.priority, -a.tick, -a.id))  # BUG: tick and id descending
                i += 1
            mb = max(mb, len(h))
            out.append((t, -h.pop()[2]))
            t += 1
        return D.QueueResult(out, mb, "binary-heap")
    D.run_heap = run_heap


def _missing_validation():
    """Missing validation check: crates are not validated (negative weights accepted)."""
    validation.check_crates = lambda *a, **k: None
    A.check_crates = validation.check_crates


def _penalty_of_source():
    """Wrong cost model: the penalty is charged for the location being LEFT."""
    orig = B.build_graph

    def build_graph(V, roads, penalty, closed=(), minutes_of=None):
        validation.check_network(V, roads, penalty)
        closed = set(closed)
        adj = [[] for _ in range(V)]
        for r in roads:
            if r.no in closed:
                continue
            m = r.minutes if minutes_of is None else minutes_of(r)
            adj[r.u].append((r.v, m + penalty[r.u], r.no))  # BUG: penalty[u]
            adj[r.v].append((r.u, m + penalty[r.v], r.no))  # BUG: penalty[v]
        for lst in adj:
            lst.sort()
        return adj
    B.build_graph = build_graph
    B._orig_build_graph = orig


def _knapsack_reuses_crates():
    """Wrong loop direction: ascending capacity lets one crate be taken many times."""
    def knapsack_dp(ids, weights, values, capacity, stats=None, deadline=None):
        validation.check_crates(weights, values, capacity)
        W = capacity
        dp = [0] * (W + 1)
        for w, v in zip(weights, values):
            for c in range(w, W + 1):  # BUG: should run from W down to w
                if dp[c - w] + v > dp[c]:
                    dp[c] = dp[c - w] + v
        return A.LoadResult(dp[W], W, [], "knapsack-dp", capacity)
    A.knapsack_dp = knapsack_dp


FAULTS = {
    "touching_incompatible": _touching_incompatible,
    "wrong_tie_rule": _wrong_tie_rule,
    "missing_validation": _missing_validation,
    "penalty_of_source": _penalty_of_source,
    "knapsack_reuses_crates": _knapsack_reuses_crates,
}


def apply(name):
    if name not in FAULTS:
        raise SystemExit("unknown fault %s; choose from %s" % (name, sorted(FAULTS)))
    FAULTS[name]()
