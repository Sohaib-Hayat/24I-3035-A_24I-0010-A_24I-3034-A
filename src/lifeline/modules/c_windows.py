"""Module C - Rescue scheduling (interval scheduling).

Windows [start, finish); two windows are compatible if they do not overlap.
Touching windows (one finishes when the other starts) ARE compatible.

primary (count) : earliest_finish   - sort by finish (tie id), take if start >= last finish, O(n log n)
primary (value) : weighted_dp       - sort by finish, p(j) by binary search, DP + traceback, O(n log n)
baseline        : greedy_value      - highest value first (tie id), take if compatible with all taken;
                                      O(n log n + n*k); not optimal
baseline        : exhaustive        - all 2^n subsets, small n only (tier S reference)

Operation counts (Selection and tabulation): items examined, table cells computed,
binary-search probes; sorting is preprocessing (comparisons, moves).
"""
from ..core.sorting import merge_sort
from ..core.util import NO_DEADLINE
from ..validation import check_windows


class ScheduleResult:
    def __init__(self, chosen, count, value, algorithm):
        self.chosen = chosen  # window ids sorted by start
        self.count = count
        self.value = value
        self.algorithm = algorithm

    def __repr__(self):
        return "ScheduleResult(%s: %d windows, value %d)" % (self.algorithm, self.count, self.value)


def compatible(a, b):
    """Touching windows are compatible: [s,f) intervals."""
    return a.finish <= b.start or b.finish <= a.start


def by_finish(windows, stats=None):
    return merge_sort(windows, lambda a, b: (a.finish, a.id) < (b.finish, b.id), stats)


def earliest_finish(windows, stats=None, sort_stats=None):
    check_windows(windows)
    ws = by_finish(windows, sort_stats)
    chosen = []
    last = None
    for w in ws:
        if last is None or w.start >= last:
            chosen.append(w)
            last = w.finish
    if stats is not None:
        stats["items_examined"] = stats.get("items_examined", 0) + len(ws)
    return ScheduleResult([w.id for w in chosen], len(chosen), sum(w.value for w in chosen), "earliest-finish")


def weighted_dp(windows, stats=None, sort_stats=None):
    check_windows(windows)
    ws = by_finish(windows, sort_stats)
    n = len(ws)
    fin = [w.finish for w in ws]
    # p[j] = number of windows (in finish order) that finish <= start of window j
    p = [0] * n
    probes = 0
    for j in range(n):
        s = ws[j].start
        lo, hi = 0, j  # search among windows before j (they finish <= finish_j)
        while lo < hi:
            mid = (lo + hi) >> 1
            probes += 1
            if fin[mid] <= s:
                lo = mid + 1
            else:
                hi = mid
        p[j] = lo
    opt = [0] * (n + 1)
    take = bytearray(n + 1)
    for j in range(1, n + 1):
        inc = ws[j - 1].value + opt[p[j - 1]]
        if inc > opt[j - 1]:
            opt[j] = inc
            take[j] = 1
        else:
            opt[j] = opt[j - 1]
    chosen = []
    j = n
    while j > 0:
        if take[j]:
            chosen.append(ws[j - 1])
            j = p[j - 1]
        else:
            j -= 1
    chosen.reverse()
    if stats is not None:
        stats["cells"] = stats.get("cells", 0) + n
        stats["probes"] = stats.get("probes", 0) + probes
        stats["items_examined"] = stats.get("items_examined", 0) + n
    return ScheduleResult([w.id for w in chosen], len(chosen), opt[n], "weighted-dp")


def greedy_value(windows, stats=None, sort_stats=None):
    """Baseline: highest value first. Compatibility checked against the taken
    windows kept sorted by start (binary search for the neighbours)."""
    check_windows(windows)
    order = merge_sort(windows, lambda a, b: (-a.value, a.id) < (-b.value, b.id), sort_stats)
    taken = []  # sorted by start
    examined = 0
    for w in order:
        examined += 1
        lo, hi = 0, len(taken)
        while lo < hi:
            mid = (lo + hi) >> 1
            if taken[mid].start < w.start:
                lo = mid + 1
            else:
                hi = mid
        ok = True
        if lo > 0 and taken[lo - 1].finish > w.start:
            ok = False
        if ok and lo < len(taken) and taken[lo].start < w.finish:
            ok = False
        if ok:
            taken.insert(lo, w)
    if stats is not None:
        stats["items_examined"] = stats.get("items_examined", 0) + examined
    return ScheduleResult([w.id for w in taken], len(taken), sum(w.value for w in taken), "greedy-value")


def exhaustive(windows, objective="value", stats=None, deadline=NO_DEADLINE):
    """Baseline: depth-first enumeration of all compatible subsets (each subset
    evaluated once). Exponential; small n only."""
    check_windows(windows)
    ws = by_finish(windows)
    n = len(ws)
    if n > 40:
        raise ValueError("exhaustive search refused for n=%d" % n)
    best = [(-1, -1), []]
    count = [0]
    cur = []

    def key(sel):
        c = len(sel)
        v = sum(w.value for w in sel)
        return (c, v) if objective == "count" else (v, c)

    # enumerate every subset (include/exclude), pruning only incompatibility
    def rec(i, last_finish):
        count[0] += 1
        if (count[0] & 0xFFFF) == 0:
            deadline.check()
        if i == n:
            k = key(cur)
            if k > best[0]:
                best[0] = k
                best[1] = list(cur)
            return
        w = ws[i]
        if w.start >= last_finish:
            cur.append(w)
            rec(i + 1, w.finish)
            cur.pop()
        rec(i + 1, last_finish)

    rec(0, -1)
    if stats is not None:
        stats["subsets"] = stats.get("subsets", 0) + count[0]
    sel = sorted(best[1], key=lambda w: (w.start, w.id))
    return ScheduleResult([w.id for w in sel], len(sel), sum(w.value for w in sel), "exhaustive-" + objective)


def available_on_day(windows, day):
    """Campaign rule: windows whose window_id + day is divisible by 5 are unavailable."""
    return [w for w in windows if (w.id + day) % 5 != 0]
