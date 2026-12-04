"""Module B - Route planning on today's map.

Directed step u->v costs minutes(u,v) + penalty(v). Every open road gives two steps.

primary  : dijkstra        - binary heap (own), lazy deletion, O((V+E) log V)
also     : bfs             - level-by-level exploration, neighbours in ascending id:
                             reachable set and the fewest-roads route, O(V+E)
baseline : bellman_ford    - |V|-1 rounds of relaxing every directed step, early exit
                             when a round changes nothing, O(VE)

Operation counts (Map exploration and routes): nodes visited, edges examined,
relaxations attempted, queue operations, maximum queue size.
"""
from ..core.heap import BinaryHeap
from ..core.util import NO_DEADLINE
from ..validation import check_network, check_source

INF = float("inf")


def build_graph(V, roads, penalty, closed=(), minutes_of=None):
    """Adjacency lists adj[u] = [(v, cost, road_no), ...] sorted by v ascending.

    closed     : iterable of closed road numbers
    minutes_of : optional function road -> minutes of the day (e.g. storm x1.5)
    """
    check_network(V, roads, penalty)
    closed = set(closed)
    adj = [[] for _ in range(V)]
    for r in roads:
        if r.no in closed:
            continue
        m = r.minutes if minutes_of is None else minutes_of(r)
        adj[r.u].append((r.v, m + penalty[r.v], r.no))
        adj[r.v].append((r.u, m + penalty[r.u], r.no))
    for lst in adj:
        lst.sort()  # library sort for adjacency building (data handling, documented)
    return adj


def dijkstra(adj, src, stats=None, deadline=NO_DEADLINE):
    V = len(adj)
    check_source(V, src)
    dist = [INF] * V
    parent = [-1] * V
    done = [False] * V
    dist[src] = 0
    h = BinaryHeap()
    h.push((0, src))
    visited = edges = relax = 0
    max_q = 1
    while len(h):
        d, u = h.pop()
        if done[u]:
            continue  # stale entry (lazy deletion)
        done[u] = True
        visited += 1
        for (v, c, _) in adj[u]:
            edges += 1
            if done[v]:
                continue
            nd = d + c
            relax += 1
            if nd < dist[v]:
                dist[v] = nd
                parent[v] = u
                h.push((nd, v))
                if len(h) > max_q:
                    max_q = len(h)
        if (visited & 1023) == 0:
            deadline.check()
    if stats is not None:
        hs = h.stats()
        stats.update(nodes_visited=visited, edges_examined=edges, relaxations=relax,
                     queue_ops=hs["queue_ops"], heap_comparisons=hs["comparisons"],
                     heap_moves=hs["moves"], max_queue=max_q)
    return dist, parent


def bfs(adj, src, stats=None):
    V = len(adj)
    check_source(V, src)
    hops = [-1] * V
    parent = [-1] * V
    hops[src] = 0
    q = [src]
    head = 0
    edges = 0
    while head < len(q):
        u = q[head]
        head += 1
        for (v, _, _) in adj[u]:  # ascending id
            edges += 1
            if hops[v] < 0:
                hops[v] = hops[u] + 1
                parent[v] = u
                q.append(v)
    if stats is not None:
        stats.update(nodes_visited=len(q), edges_examined=edges, queue_ops=2 * len(q))
    return hops, parent, q


def bellman_ford(adj, src, stats=None, deadline=NO_DEADLINE):
    V = len(adj)
    check_source(V, src)
    arcs = [(u, v, c) for u in range(V) for (v, c, _) in adj[u]]
    dist = [INF] * V
    parent = [-1] * V
    dist[src] = 0
    relax = 0
    rounds = 0
    for _ in range(V - 1):
        rounds += 1
        changed = False
        for (u, v, c) in arcs:
            du = dist[u]
            if du == INF:
                continue
            relax += 1
            if du + c < dist[v]:
                dist[v] = du + c
                parent[v] = u
                changed = True
        deadline.check()
        if not changed:
            break
    if stats is not None:
        stats.update(relaxations=relax, rounds=rounds, edges_examined=rounds * len(arcs))
    return dist, parent


def path_to(parent, src, t):
    if t == src:
        return [src]
    if parent[t] < 0:
        return None
    p = [t]
    while p[-1] != src:
        p.append(parent[p[-1]])
        if len(p) > len(parent) + 1:
            raise RuntimeError("parent pointers contain a cycle")
    p.reverse()
    return p


def path_cost(adj, path):
    """Cost of a route along open roads; None if a step uses no open road."""
    if path is None:
        return None
    total = 0
    for a, b in zip(path, path[1:]):
        best = None
        for (v, c, _) in adj[a]:
            if v == b and (best is None or c < best):
                best = c
        if best is None:
            return None
        total += best
    return total


class RouteResult:
    def __init__(self, src, target, cost, path, reachable, bfs_path, bfs_cost):
        self.src = src
        self.target = target
        self.cost = cost              # None if unreachable
        self.path = path              # list of locations or None
        self.reachable = reachable    # sorted list of reachable locations
        self.bfs_path = bfs_path      # fewest-roads route or None
        self.bfs_cost = bfs_cost      # its travel cost

    @property
    def ok(self):
        return self.path is not None


def plan_route(V, roads, penalty, src, target, closed=(), minutes_of=None, algorithm="dijkstra", stats=None):
    adj = build_graph(V, roads, penalty, closed, minutes_of)
    check_source(V, target)
    if algorithm == "dijkstra":
        dist, parent = dijkstra(adj, src, stats)
    elif algorithm == "bellman-ford":
        dist, parent = bellman_ford(adj, src, stats)
    else:
        raise ValueError("unknown algorithm %s" % algorithm)
    hops, bpar, order = bfs(adj, src)
    reach = sorted(order)
    if dist[target] == INF:
        return RouteResult(src, target, None, None, reach, None, None)
    p = path_to(parent, src, target)
    bp = path_to(bpar, src, target)
    return RouteResult(src, target, dist[target], p, reach, bp, path_cost(adj, bp))
