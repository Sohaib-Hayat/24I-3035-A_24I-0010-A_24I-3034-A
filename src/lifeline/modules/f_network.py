"""Module F - Network planning (minimum spanning tree of the reachable part).

Cable must link every location reachable from the HQ over today's open roads,
at minimum total cable cost. Unreachable locations cannot be linked at all
(their roads are cut off), so the answer is a spanning tree of the HQ component.

primary  : kruskal    - own merge sort of open roads by (cable, road_no), union-find with
                        path compression (path halving) and union by size, O(E log E)
baseline : prim_heap  - own binary heap, lazy deletion, from the HQ, O(E log V)

Both give the same total cost (tested); road sets may differ only when costs tie.
Operation counts (Cable layout): edges examined, find steps, unions, queue operations.
"""
from ..core.heap import BinaryHeap
from ..core.sorting import merge_sort
from ..validation import check_network, check_source


class UnionFind:
    __slots__ = ("parent", "size", "find_steps", "unions")

    def __init__(self, n):
        self.parent = list(range(n))
        self.size = [1] * n
        self.find_steps = 0
        self.unions = 0

    def find(self, x):
        p = self.parent
        while p[x] != x:
            p[x] = p[p[x]]  # path halving
            x = p[x]
            self.find_steps += 1
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        self.unions += 1
        return True


class CableResult:
    def __init__(self, roads, cost, covered, algorithm):
        self.roads = roads      # chosen road numbers, ascending
        self.cost = cost
        self.covered = covered  # number of locations linked (HQ component size)
        self.algorithm = algorithm

    def __repr__(self):
        return "CableResult(%s: %d roads, cost %d, %d locations)" % (self.algorithm, len(self.roads), self.cost, self.covered)


def reachable_set(V, open_roads, src):
    adj = [[] for _ in range(V)]
    for r in open_roads:
        adj[r.u].append(r.v)
        adj[r.v].append(r.u)
    seen = [False] * V
    seen[src] = True
    q = [src]
    for u in q:
        for v in adj[u]:
            if not seen[v]:
                seen[v] = True
                q.append(v)
    return seen, len(q)


def _open(V, roads, penalty, closed, src):
    check_network(V, roads, penalty)
    check_source(V, src)
    closed = set(closed)
    return [r for r in roads if r.no not in closed]


def kruskal(V, roads, penalty, closed=(), src=0, stats=None, sort_stats=None):
    open_roads = _open(V, roads, penalty, closed, src)
    seen, covered = reachable_set(V, open_roads, src)
    cand = [r for r in open_roads if seen[r.u]]  # both ends then reachable
    order = merge_sort(cand, lambda a, b: (a.cable, a.no) < (b.cable, b.no), sort_stats)
    uf = UnionFind(V)
    chosen = []
    cost = 0
    examined = 0
    need = covered - 1
    for r in order:
        if len(chosen) == need:
            break
        examined += 1
        if uf.union(r.u, r.v):
            chosen.append(r.no)
            cost += r.cable
    if stats is not None:
        stats.update(edges_examined=examined, find_steps=uf.find_steps, unions=uf.unions)
    chosen.sort()
    return CableResult(chosen, cost, covered, "kruskal")


def prim_heap(V, roads, penalty, closed=(), src=0, stats=None):
    open_roads = _open(V, roads, penalty, closed, src)
    adj = [[] for _ in range(V)]
    for r in open_roads:
        adj[r.u].append((r.v, r))
        adj[r.v].append((r.u, r))
    intree = [False] * V
    h = BinaryHeap()
    intree[src] = True
    covered = 1
    examined = 0
    for (v, r) in adj[src]:
        examined += 1
        h.push((r.cable, r.no, v))
    chosen = []
    cost = 0
    while len(h):
        c, no, v = h.pop()
        if intree[v]:
            continue
        intree[v] = True
        covered += 1
        chosen.append(no)
        cost += c
        for (w, r) in adj[v]:
            examined += 1
            if not intree[w]:
                h.push((r.cable, r.no, w))
    if stats is not None:
        hs = h.stats()
        stats.update(edges_examined=examined, queue_ops=hs["queue_ops"], heap_comparisons=hs["comparisons"])
    chosen.sort()
    return CableResult(chosen, cost, covered, "prim-heap")
