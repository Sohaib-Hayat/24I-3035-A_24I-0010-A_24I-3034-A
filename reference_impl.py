"""Independent reference implementations used ONLY for verification.

They are written differently from src/ (itertools enumeration, library heapq /
sorted, Python big integers) so that a shared bug is unlikely. They are slow
and only run on small inputs.
"""
import heapq
from itertools import combinations, permutations, product


def knapsack(weights, values, cap):
    best = 0
    n = len(weights)
    for r in range(n + 1):
        for comb in combinations(range(n), r):
            if sum(weights[i] for i in comb) <= cap:
                best = max(best, sum(values[i] for i in comb))
    return best


def windows(wins, objective):
    best = (0, 0)
    n = len(wins)
    for r in range(n + 1):
        for comb in combinations(wins, r):
            s = sorted(comb, key=lambda w: w.start)
            if all(a.finish <= b.start for a, b in zip(s, s[1:])):
                k = (len(s), sum(w.value for w in s)) if objective == "count" else (sum(w.value for w in s), len(s))
                best = max(best, k)
    return best[0]


def floyd(V, roads, penalty, closed=()):
    INF = float("inf")
    d = [[INF] * V for _ in range(V)]
    for i in range(V):
        d[i][i] = 0
    for r in roads:
        if r.no in closed:
            continue
        d[r.u][r.v] = min(d[r.u][r.v], r.minutes + penalty[r.v])
        d[r.v][r.u] = min(d[r.v][r.u], r.minutes + penalty[r.u])
    for k in range(V):
        for i in range(V):
            for j in range(V):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    return d


def queue_order(alarms):
    """Tick-by-tick simulation with sorted() over the present alarms."""
    pending = []
    out = []
    i = 0
    t = 0
    al = list(alarms)
    while i < len(al) or pending:
        if not pending and al[i].tick > t:
            t = al[i].tick
        while i < len(al) and al[i].tick <= t:
            pending.append(al[i])
            i += 1
        pending = sorted(pending, key=lambda a: (-a.priority, a.tick, a.id))
        out.append((t, pending.pop(0).id))
        t += 1
    return out


def find_all(text, pat):
    out = []
    i = text.find(pat)
    while i != -1:
        out.append(i)
        i = text.find(pat, i + 1)
    return out


def edit_distance(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def huffman_cost(text):
    freq = {}
    for c in text:
        freq[c] = freq.get(c, 0) + 1
    if len(freq) == 1:
        return len(text)
    h = list(freq.values())
    heapq.heapify(h)
    cost = 0
    while len(h) > 1:
        a = heapq.heappop(h)
        b = heapq.heappop(h)
        cost += a + b
        heapq.heappush(h, a + b)
    return cost


def mst_cost_bruteforce(V, roads):
    """Minimum over all (V-1)-road subsets that form a spanning tree (tiny graphs)."""
    best = None
    for comb in combinations(roads, V - 1):
        parent = list(range(V))

        def f(x):
            while parent[x] != x:
                x = parent[x]
            return x
        ok = True
        for r in comb:
            a, b = f(r.u), f(r.v)
            if a == b:
                ok = False
                break
            parent[a] = b
        if ok:
            c = sum(r.cable for r in comb)
            best = c if best is None else min(best, c)
    return best


def chain_bruteforce(dims):
    from functools import lru_cache

    @lru_cache(None)
    def best(i, j):
        if i == j:
            return 0
        return min(best(i, k) + best(k + 1, j) + dims[i] * dims[k + 1] * dims[j + 1] for k in range(i, j))
    return best(0, len(dims) - 2)


def drum_bruteforce(prices, L):
    from functools import lru_cache

    @lru_cache(None)
    def best(x):
        if x == 0:
            return 0
        return max(prices[j - 1] + best(x - j) for j in range(1, x + 1))
    return best(L)


def sat_bruteforce(nvars, clauses):
    for bits in product((0, 1), repeat=nvars):
        if all(any((bits[abs(l) - 1] == 1) == (l > 0) for l in c) for c in clauses):
            return True
    return False


def subset_exists(values, target):
    reach = {0}
    for v in values:
        reach |= {s + v for s in reach if s + v <= target}
    return target in reach


def tour_bruteforce(points):
    n = len(points)
    best = None
    for perm in permutations(range(1, n)):
        o = (0,) + perm
        L = sum(abs(points[o[i]][0] - points[o[(i + 1) % n]][0]) + abs(points[o[i]][1] - points[o[(i + 1) % n]][1]) for i in range(n))
        best = L if best is None else min(best, L)
    return best


def min_cover_size(n, edges):
    for k in range(n + 1):
        for comb in combinations(range(n), k):
            s = set(comb)
            if all(u in s or v in s for u, v in edges):
                return k


def closest_pair(points):
    best = None
    for i in range(len(points)):
        for j in range(i + 1, len(points)):
            d = (points[i][0] - points[j][0]) ** 2 + (points[i][1] - points[j][1]) ** 2
            if best is None or (d, i, j) < best:
                best = (d, i, j)
    return best
