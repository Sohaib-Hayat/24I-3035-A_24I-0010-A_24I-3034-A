"""Module H - Hard planning questions (NP-hard; exact on small inputs, clearly
labelled heuristics on large ones, explicit "none" / "unknown" results).

1. Safety rules (3-SAT): satisfying assignment or none.
   primary  : dpll          - unit propagation + most-frequent-variable branching
   baseline : brute_sat     - all 2^n assignments
2. Rations (subset sum): selection summing exactly to the target, or none.
   primary  : subset_sum_dp - reachability DP over sums with first-reacher pointers, O(nT)
   baseline : brute_subset  - all 2^n subsets (Gray code)
3. Tour (TSP, Manhattan): shortest closed tour from site 0.
   primary  : held_karp     - exact DP over subsets, O(n^2 2^n), used for n <= HK_LIMIT
              nn_two_opt    - nearest neighbour + 2-opt (heuristic, no optimality proof) for larger n
   baseline : brute_tour    - all (n-1)! orders (tiny n); nearest_neighbour (plain NN) on large n
4. Sensors (vertex cover): at most k nodes touching every edge, or none.
   primary  : cover_bounded - bounded search tree with degree-1, high-degree (Buss) and
                              edge-count rules, branching on a max-degree vertex v: {v} or N(v)
   baseline : cover_2approx - both ends of a maximal matching (<= 2 OPT, may exceed k)
              brute_cover   - all subsets of size <= k (tiny n)

Operation counts (Hard problems): search nodes, assignments/subsets tried, DP cells/states,
elementary verifier checks (clause or edge checks).
"""
from itertools import combinations

from ..core.util import NO_DEADLINE, manhattan
from ..validation import check_cnf, check_items, check_points, check_graph

HK_LIMIT = 16  # tier S and M site counts (<= 16) are solved exactly; tier L uses NN + 2-opt


# ================================================================ SAT

def verify_assignment(clauses, assign):
    """assign: dict or list indexed by switch -> 0/1."""
    for c in clauses:
        if not any((assign[abs(l)] == 1) == (l > 0) for l in c):
            return False
    return True


def dpll(nvars, clauses, stats=None, deadline=NO_DEADLINE):
    check_cnf(nvars, clauses)
    val = [0] * (nvars + 1)  # 0 unassigned, 1 true, -1 false
    trail = []
    cnt = {"nodes": 0, "props": 0, "clause_checks": 0}
    cl = [tuple(c) for c in clauses]

    def lit_val(l):
        a = val[l if l > 0 else -l]
        if a == 0:
            return 0
        return a if l > 0 else -a

    def propagate():
        while True:
            unit = None
            for c in cl:
                cnt["clause_checks"] += 1
                sat = False
                free = 0
                last = 0
                for l in c:
                    x = lit_val(l)
                    if x == 1:
                        sat = True
                        break
                    if x == 0:
                        free += 1
                        last = l
                if sat:
                    continue
                if free == 0:
                    return False
                if free == 1:
                    unit = last
                    break
            if unit is None:
                return True
            v = abs(unit)
            val[v] = 1 if unit > 0 else -1
            trail.append(v)
            cnt["props"] += 1

    def choose():
        score = {}
        for c in cl:
            if any(lit_val(l) == 1 for l in c):
                continue
            for l in c:
                if lit_val(l) == 0:
                    score[l] = score.get(l, 0) + 1
        if not score:
            return None
        best = None
        for l, s in score.items():
            v = abs(l)
            tot = s + score.get(-l, 0)
            key = (tot, -v)
            if best is None or key > best[0]:
                pol = l if s >= score.get(-l, 0) else -l
                best = (key, pol)
        return best[1]

    def undo(mark):
        while len(trail) > mark:
            val[trail.pop()] = 0

    def solve():
        cnt["nodes"] += 1
        if (cnt["nodes"] & 255) == 0:
            deadline.check()
        mark = len(trail)
        if not propagate():
            undo(mark)
            return False
        lit = choose()
        if lit is None:
            return True
        for l in (lit, -lit):
            m2 = len(trail)
            v = abs(l)
            val[v] = 1 if l > 0 else -1
            trail.append(v)
            if solve():
                return True
            undo(m2)
        undo(mark)
        return False

    import sys
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(max(old, 10 * nvars + 1000))
    try:
        ok = solve()
    finally:
        sys.setrecursionlimit(old)
    if stats is not None:
        stats.update(search_nodes=cnt["nodes"], unit_props=cnt["props"], clause_checks=cnt["clause_checks"])
    if not ok:
        return None
    return {v: (1 if val[v] == 1 else 0) for v in range(1, nvars + 1)}  # free switches -> OFF


def brute_sat(nvars, clauses, stats=None, deadline=NO_DEADLINE):
    check_cnf(nvars, clauses)
    cl =[[(abs(l) - 1, l > 0) for l in c] for c in clauses]
    tried = checks = 0
    found = None
    for mask in range(1 << nvars):
        tried += 1
        ok = True
        for c in cl:
            checks += 1
            if not any(((mask >> b) & 1) == s for (b, s) in c):
                ok = False
                break
        if ok:
            found = mask
            break
        if (tried & 0x3FFF) == 0:
            deadline.check()
    if stats is not None:
        stats.update(assignments=tried, clause_checks=checks)
    if found is None:
        return None
    return {v: (found >> (v - 1)) & 1 for v in range(1, nvars + 1)}


# ================================================================ subset sum

def subset_sum_dp(values, target, stats=None, deadline=NO_DEADLINE):
    """Returns a list of item indices summing exactly to target, or None."""
    check_items(values, target)
    T = target
    who = [-1] * (T + 1)  # who[s] = index of the item that first reached sum s
    who[0] = -2
    cells = 0
    for i, v in enumerate(values):
        if v > T:
            continue
        for s in range(T, v - 1, -1):  # descending: each item used once
            if who[s] == -1 and who[s - v] != -1:
                who[s] = i
        cells += T - v + 1
        if who[T] != -1:
            break
        deadline.check()
    if stats is not None:
        stats["cells"] = stats.get("cells", 0) + cells
    if who[T] == -1:
        return None
    out = []
    s = T
    while s > 0:
        i = who[s]
        out.append(i)
        s -= values[i]
    return sorted(out)


def brute_subset(values, target, stats=None, deadline=NO_DEADLINE):
    check_items(values, target)
    n = len(values)
    if n > 40:
        raise ValueError("brute force refused for n=%d" % n)
    mask = 0
    cur = 0
    tried = 1
    found = 0 if target == 0 else None
    if found is None:
        for k in range(1, 1 << n):
            b = (k & -k).bit_length() - 1
            mask ^= 1 << b
            cur += values[b] if mask >> b & 1 else -values[b]
            tried += 1
            if cur == target:
                found = mask
                break
            if (k & 0xFFFF) == 0:
                deadline.check()
    if stats is not None:
        stats["subsets"] = stats.get("subsets", 0) + tried
    if found is None:
        return None
    return [i for i in range(n) if found >> i & 1]


# ================================================================ tour

def tour_length(points, order):
    return sum(manhattan(points[order[i]], points[order[(i + 1) % len(order)]]) for i in range(len(order)))


def held_karp(points, stats=None, deadline=NO_DEADLINE):
    check_points(points)
    n = len(points)
    if n <= 2:
        order = list(range(n))
        return tour_length(points, order) if n else 0, order
    d = [[manhattan(p, q) for q in points] for p in points]
    m = n - 1  # cities 1..n-1 -> bits 0..m-1
    FULL = 1 << m
    INF = float("inf")
    dp = [[INF] * m for _ in range(FULL)]
    par = [[-1] * m for _ in range(FULL)]
    for j in range(m):
        dp[1 << j][j] = d[0][j + 1]
    states = 0
    for mask in range(1, FULL):
        row = dp[mask]
        for j in range(m):
            cj = row[j]
            if cj == INF or not (mask >> j) & 1:
                continue
            dj = d[j + 1]
            rest = (FULL - 1) & ~mask
            k = 0
            while rest:
                if rest & 1:
                    nm = mask | (1 << k)
                    c = cj + dj[k + 1]
                    states += 1
                    if c < dp[nm][k]:
                        dp[nm][k] = c
                        par[nm][k] = j
                rest >>= 1
                k += 1
        if (mask & 1023) == 0:
            deadline.check()
    best = INF
    bj = -1
    for j in range(m):
        c = dp[FULL - 1][j] + d[j + 1][0]
        if c < best:
            best, bj = c, j
    order = []
    mask = FULL - 1
    j = bj
    while j >= 0:
        order.append(j + 1)
        pj = par[mask][j]
        mask &= ~(1 << j)
        j = pj
    order.append(0)
    order.reverse()
    if stats is not None:
        stats["states"] = stats.get("states", 0) + states
    return best, order


def nearest_neighbour(points, stats=None):
    check_points(points)
    n = len(points)
    if n == 0:
        return 0, []
    seen = [False] * n
    seen[0] = True
    order = [0]
    checks = 0
    for _ in range(n - 1):
        cur = points[order[-1]]
        best = None
        bi = -1
        for i in range(n):
            if not seen[i]:
                checks += 1
                dd = manhattan(cur, points[i])
                if best is None or dd < best:
                    best, bi = dd, i
        seen[bi] = True
        order.append(bi)
    if stats is not None:
        stats["distance_checks"] = stats.get("distance_checks", 0) + checks
    return tour_length(points, order), order


def two_opt(points, order, stats=None, deadline=NO_DEADLINE, max_passes=1000):
    """First-improvement 2-opt with Manhattan distance; site 0 stays first."""
    order = list(order)
    n = len(order)
    if n < 4:
        return tour_length(points, order), order
    P = points
    passes = 0
    evals = 0
    improved = True
    while improved and passes < max_passes:
        improved = False
        passes += 1
        for i in range(0, n - 2):
            a, b = P[order[i]], P[order[i + 1]]
            dab = abs(a[0] - b[0]) + abs(a[1] - b[1])
            for j in range(i + 2, n if i > 0 else n - 1):
                c, e = P[order[j]], P[order[(j + 1) % n]]
                evals += 1
                delta = (abs(a[0] - c[0]) + abs(a[1] - c[1]) + abs(b[0] - e[0]) + abs(b[1] - e[1])
                         - dab - abs(c[0] - e[0]) - abs(c[1] - e[1]))
                if delta < 0:
                    order[i + 1:j + 1] = order[i + 1:j + 1][::-1]
                    improved = True
                    b = P[order[i + 1]]
                    dab = abs(a[0] - b[0]) + abs(a[1] - b[1])
            deadline.check()
    if stats is not None:
        stats["two_opt_evals"] = stats.get("two_opt_evals", 0) + evals
        stats["two_opt_passes"] = stats.get("two_opt_passes", 0) + passes
    return tour_length(points, order), order


def nn_two_opt(points, stats=None, deadline=NO_DEADLINE):
    _, order = nearest_neighbour(points, stats)
    return two_opt(points, order, stats, deadline)


def brute_tour(points, stats=None, deadline=NO_DEADLINE):
    from itertools import permutations
    check_points(points)
    n = len(points)
    if n > 12:
        raise ValueError("brute force refused for n=%d" % n)
    if n <= 2:
        return held_karp(points)
    best = None
    bo = None
    cnt = 0
    for perm in permutations(range(1, n)):
        cnt += 1
        order = (0,) + perm
        L = tour_length(points, order)
        if best is None or L < best:
            best, bo = L, list(order)
        if (cnt & 0x3FFF) == 0:
            deadline.check()
    if stats is not None:
        stats["tours"] = stats.get("tours", 0) + cnt
    return best, bo


def solve_tour(points, stats=None, deadline=NO_DEADLINE):
    """Exact Held-Karp up to HK_LIMIT sites, otherwise NN + 2-opt (heuristic)."""
    if len(points) <= HK_LIMIT:
        L, o = held_karp(points, stats, deadline)
        return L, o, "held-karp (exact)"
    L, o = nn_two_opt(points, stats, deadline)
    return L, o, "nn+2opt (heuristic)"


# ================================================================ vertex cover

def is_cover(edges, cover):
    s = set(cover)
    return all(u in s or v in s for (u, v) in edges)


def cover_2approx(n, edges, stats=None):
    check_graph(n, edges)
    used = [False] * n
    cover = []
    checks = 0
    for (u, v) in edges:
        checks += 1
        if not used[u] and not used[v]:
            used[u] = used[v] = True
            cover += [u, v]
    if stats is not None:
        stats["edge_checks"] = stats.get("edge_checks", 0) + checks
    return sorted(cover)


def cover_bounded(n, edges, k, stats=None, deadline=NO_DEADLINE):
    """Cover of size <= k, or None if none exists."""
    check_graph(n, edges)
    adj = [set() for _ in range(n)]
    for (u, v) in edges:
        adj[u].add(v)
        adj[v].add(u)
    m = [len(set((min(u, v), max(u, v)) for (u, v) in edges))]
    nodes = [0]
    chosen = []

    def remove(v):
        nb = list(adj[v])
        for w in nb:
            adj[w].discard(v)
        adj[v].clear()
        m[0] -= len(nb)
        return nb

    def restore(v, nb):
        for w in nb:
            adj[w].add(v)
            adj[v].add(w)
        m[0] += len(nb)

    def take(v, log):
        log.append((v, remove(v)))
        chosen.append(v)

    def rollback(log):
        while log:
            v, nb = log.pop()
            restore(v, nb)
            chosen.pop()

    def search(k):
        nodes[0] += 1
        if (nodes[0] & 1023) == 0:
            deadline.check()
        log = []
        # reduction rules, applied until none fires
        while True:
            if m[0] == 0:
                return True
            if k <= 0:
                rollback(log)
                return False
            fired = False
            maxd = 0
            maxv = -1
            for v in range(n):
                d = len(adj[v])
                if d > k:  # Buss: v must be in every cover of size <= k
                    take(v, log)
                    k -= 1
                    fired = True
                    break
                if d == 1:  # degree-1: taking the neighbour is never worse
                    (w,) = adj[v]
                    take(w, log)
                    k -= 1
                    fired = True
                    break
                if d > maxd:
                    maxd, maxv = d, v
            if fired:
                continue
            if m[0] > k * maxd:  # k vertices cover at most k*maxdeg edges
                rollback(log)
                return False
            break
        v = maxv
        # branch 1: v in the cover
        sub = []
        take(v, sub)
        if search(k - 1):
            return True
        rollback(sub)
        # branch 2: all neighbours of v in the cover
        nb = sorted(adj[v])
        if len(nb) <= k:
            sub = []
            for w in nb:
                take(w, sub)
            if search(k - len(nb)):
                return True
            rollback(sub)
        rollback(log)
        return False

    import sys
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(max(old, 20 * n + 1000))
    try:
        ok = search(k)
    finally:
        sys.setrecursionlimit(old)
    if stats is not None:
        stats["search_nodes"] = stats.get("search_nodes", 0) + nodes[0]
    if not ok:
        return None
    return sorted(chosen)


def min_cover(n, edges, stats=None, deadline=NO_DEADLINE):
    """Smallest cover by trying k = lower bound, lower bound + 1, ...
    Lower bound: size of a maximal matching."""
    approx = cover_2approx(n, edges)
    lb = len(approx) // 2
    for k in range(lb, len(approx) + 1):
        c = cover_bounded(n, edges, k, stats, deadline)
        if c is not None:
            return c
    return approx


def brute_cover(n, edges, k, stats=None, deadline=NO_DEADLINE):
    check_graph(n, edges)
    tried = 0
    for size in range(0, k + 1):
        for comb in combinations(range(n), size):
            tried += 1
            if is_cover(edges, comb):
                if stats is not None:
                    stats["subsets"] = stats.get("subsets", 0) + tried
                return list(comb)
            if (tried & 0x3FFF) == 0:
                deadline.check()
    if stats is not None:
        stats["subsets"] = stats.get("subsets", 0) + tried
    return None
