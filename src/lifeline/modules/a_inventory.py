"""Module A - Relief inventory (0/1 knapsack).

Problem: n indivisible crates with integer weight w_i and value v_i, capacity W.
Choose a subset of total weight <= W with maximum total value.

primary  : knapsack_dp       - DP over (crate, capacity), O(nW) time, O(nW) bits for traceback
baseline : greedy_ratio      - value/weight descending (exact fractions, tie id ascending),
                               take a crate if it still fits; O(n log n), not optimal
baseline : exhaustive        - all 2^n subsets (Gray-code order, O(1) update per subset);
                               only for small n (tier S), used as the exact reference baseline

Operation counts (Selection and tabulation): table cells computed, items examined,
subsets evaluated. Sorting inside greedy is preprocessing, counted separately.
"""
from ..core.sorting import merge_sort
from ..core.util import NO_DEADLINE
from ..validation import check_crates


class LoadResult:
    def __init__(self, value, weight, chosen, algorithm, capacity):
        self.value = value
        self.weight = weight
        self.chosen = chosen  # crate ids, ascending
        self.algorithm = algorithm
        self.capacity = capacity

    @property
    def feasible(self):
        return self.weight <= self.capacity

    def __repr__(self):
        return "LoadResult(%s: value %d, weight %d/%d, %d crates)" % (
            self.algorithm, self.value, self.weight, self.capacity, len(self.chosen))


def day_values(crates, multipliers):
    """Values of the day: floor(base value * multiplier) per category.
    multipliers maps cat -> (numerator, denominator) or int."""
    out = []
    for c in crates:
        m = multipliers.get(c.cat, 1)
        if isinstance(m, tuple):
            out.append(c.value * m[0] // m[1])
        else:
            out.append(c.value * m)
    return out


def knapsack_dp(ids, weights, values, capacity, stats=None, deadline=NO_DEADLINE):
    check_crates(weights, values, capacity)
    n = len(weights)
    W = capacity
    dp = [0] * (W + 1)
    keep = []  # keep[i] is a bytearray: 1 if crate i is taken at capacity c
    cells = 0
    for i in range(n):
        w = weights[i]
        v = values[i]
        row = bytearray(W + 1)
        if w <= W:
            # descending capacity so each crate is used at most once
            for c in range(W, w - 1, -1):
                cand = dp[c - w] + v
                if cand > dp[c]:  # strict: on ties keep the solution without crate i
                    dp[c] = cand
                    row[c] = 1
            cells += W - w + 1
        keep.append(row)
        if (i & 63) == 0:
            deadline.check()
    # traceback
    chosen = []
    c = W
    for i in range(n - 1, -1, -1):
        if keep[i][c]:
            chosen.append(ids[i])
            c -= weights[i]
    chosen.reverse()
    best = dp[W]
    tw = W - c
    if stats is not None:
        stats["cells"] = stats.get("cells", 0) + cells
        stats["items_examined"] = stats.get("items_examined", 0) + n
        stats["table_bytes"] = n * (W + 1) + 8 * (W + 1)
    return LoadResult(best, tw, chosen, "knapsack-dp", capacity)


def ratio_order(ids, weights, values, stats=None):
    """Indices sorted by value/weight descending (exact), ties by id ascending."""
    idx = list(range(len(ids)))

    def less(a, b):  # a before b
        x = values[a] * weights[b]
        y = values[b] * weights[a]
        if x != y:
            return x > y
        return ids[a] < ids[b]

    return merge_sort(idx, less, stats)


def greedy_ratio(ids, weights, values, capacity, stats=None, sort_stats=None):
    check_crates(weights, values, capacity)
    order = ratio_order(ids, weights, values, sort_stats)
    left = capacity
    val = 0
    chosen = []
    examined = 0
    for i in order:
        examined += 1
        if weights[i] <= left:
            left -= weights[i]
            val += values[i]
            chosen.append(ids[i])
    if stats is not None:
        stats["items_examined"] = stats.get("items_examined", 0) + examined
    chosen.sort()
    return LoadResult(val, capacity - left, chosen, "greedy-ratio", capacity)


def exhaustive(ids, weights, values, capacity, stats=None, deadline=NO_DEADLINE):
    """All subsets in Gray-code order: subset k differs from k-1 in one crate."""
    check_crates(weights, values, capacity)
    n = len(weights)
    if n > 40:
        raise ValueError("exhaustive search refused for n=%d" % n)
    best, best_mask = 0, 0
    cw = cv = 0
    mask = 0
    for k in range(1, 1 << n):
        b = (k & -k).bit_length() - 1  # bit that flips
        mask ^= 1 << b
        if mask >> b & 1:
            cw += weights[b]
            cv += values[b]
        else:
            cw -= weights[b]
            cv -= values[b]
        if cw <= capacity and cv > best:
            best, best_mask = cv, mask
        if (k & 0xFFFF) == 0:
            deadline.check()
    if stats is not None:
        stats["subsets"] = stats.get("subsets", 0) + (1 << n)
    chosen = [ids[i] for i in range(n) if best_mask >> i & 1]
    return LoadResult(best, sum(weights[i] for i in range(n) if best_mask >> i & 1), chosen, "exhaustive", capacity)


def load_truck(crates, capacity, values=None, algorithm="dp", stats=None):
    """Convenience entry point used by the campaign."""
    ids = [c.id for c in crates]
    ws = [c.weight for c in crates]
    vs = [c.value for c in crates] if values is None else list(values)
    if algorithm == "dp":
        return knapsack_dp(ids, ws, vs, capacity, stats)
    if algorithm == "greedy":
        return greedy_ratio(ids, ws, vs, capacity, stats)
    if algorithm == "exhaustive":
        return exhaustive(ids, ws, vs, capacity, stats)
    raise ValueError("unknown algorithm %s" % algorithm)
