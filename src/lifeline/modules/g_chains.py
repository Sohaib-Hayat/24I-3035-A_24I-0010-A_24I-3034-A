"""Module G - Chains and cuts.

1. Matrix chain: dims d_0..d_n, matrix i is d_{i-1} x d_i. Bracketing with fewest
   scalar multiplications (p x q times q x r costs p*q*r).
   primary  : matrix_chain_dp  - interval DP with split table, O(n^3) time, O(n^2) space
                                 (ties: smallest split k)
   baseline : left_to_right    - ((A1 A2) A3) ... , O(n)
2. Drum cutting: prices p_1..p_L for pieces of length 1..L; cut a drum of length L
   for maximum total price (pieces may repeat, no cut cost).
   primary  : drum_dp          - bottom-up unbounded knapsack, O(L^2) (ties: smallest first piece)
   baseline : drum_greedy      - repeatedly take the piece with the best price per length
                                 (exact fractions, tie: longer piece) that still fits, O(L log L)

Operation counts (Selection and tabulation): table cells computed, split candidates tried.
"""
from ..core.sorting import merge_sort
from ..core.util import NO_DEADLINE
from ..validation import check_dims, check_prices


def matrix_chain_dp(dims, stats=None, deadline=NO_DEADLINE):
    check_dims(dims)
    n = len(dims) - 1
    INF = float("inf")
    m = [[0] * n for _ in range(n)]
    s = [[0] * n for _ in range(n)]
    tried = 0
    for length in range(2, n + 1):
        for i in range(0, n - length + 1):
            j = i + length - 1
            best = INF
            bk = i
            di = dims[i]
            dj1 = dims[j + 1]
            mi = m[i]
            for k in range(i, j):
                c = mi[k] + m[k + 1][j] + di * dims[k + 1] * dj1
                if c < best:
                    best = c
                    bk = k
            tried += j - i
            m[i][j] = best
            s[i][j] = bk
        deadline.check()
    if stats is not None:
        stats["cells"] = stats.get("cells", 0) + n * (n - 1) // 2
        stats["splits_tried"] = stats.get("splits_tried", 0) + tried
    return m[0][n - 1], parenthesize(s, 0, n - 1)


def parenthesize(s, i, j):
    # iterative to stay safe for long chains
    def rec(i, j):
        if i == j:
            return "A%d" % (i + 1)
        k = s[i][j]
        return "(" + rec(i, k) + " " + rec(k + 1, j) + ")"
    import sys
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(max(old, 4 * (j - i + 10)))
    try:
        return rec(i, j)
    finally:
        sys.setrecursionlimit(old)


def chain_cost(dims, expr):
    """Cost of a bracketing string like ((A1 A2) A3); used to verify outputs."""
    stack = []
    total = 0
    tok = expr.replace("(", " ( ").replace(")", " ) ").split()
    for t in tok:
        if t == "(":
            stack.append("(")
        elif t == ")":
            b = stack.pop()
            a = stack.pop()
            stack.pop()  # "("
            total += a[0] * a[1] * b[1]
            stack.append((a[0], b[1]))
        else:
            i = int(t[1:])
            stack.append((dims[i - 1], dims[i]))
    return total


def left_to_right(dims, stats=None):
    check_dims(dims)
    n = len(dims) - 1
    cost = 0
    for k in range(1, n):
        cost += dims[0] * dims[k] * dims[k + 1]
    expr = "A1"
    for k in range(2, n + 1):
        expr = "(" + expr + " A%d)" % k
    if stats is not None:
        stats["cells"] = stats.get("cells", 0) + max(0, n - 1)
    return cost, expr


def drum_dp(prices, L=None, stats=None, deadline=NO_DEADLINE):
    check_prices(prices)
    if L is None:
        L = len(prices)
    if L > len(prices):
        raise ValueError("no price for pieces longer than %d" % len(prices))
    best = [0] * (L + 1)
    first = [0] * (L + 1)
    for x in range(1, L + 1):
        b = -1
        bj = 0
        for j in range(1, x + 1):
            c = prices[j - 1] + best[x - j]
            if c > b:
                b = c
                bj = j
        best[x] = b
        first[x] = bj
        if (x & 127) == 0:
            deadline.check()
    pieces = []
    x = L
    while x > 0:
        pieces.append(first[x])
        x -= first[x]
    if stats is not None:
        stats["cells"] = stats.get("cells", 0) + L * (L + 1) // 2
    return best[L], sorted(pieces)


def drum_greedy(prices, L=None, stats=None):
    check_prices(prices)
    if L is None:
        L = len(prices)
    lengths = list(range(1, L + 1))

    def less(a, b):  # a before b: higher price per length, tie longer piece
        x = prices[a - 1] * b
        y = prices[b - 1] * a
        if x != y:
            return x > y
        return a > b

    order = merge_sort(lengths, less)
    left = L
    total = 0
    pieces = []
    examined = 0
    for j in order:
        examined += 1
        if j <= left:
            k = left // j
            pieces += [j] * k
            total += k * prices[j - 1]
            left -= k * j
        if left == 0:
            break
    if stats is not None:
        stats["items_examined"] = stats.get("items_examined", 0) + examined
    return total, sorted(pieces)
