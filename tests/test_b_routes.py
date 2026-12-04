import random

import pytest

import reference_impl as ref
from lifeline.loader import Road
from lifeline.modules import b_routes as B
from lifeline.pool import synthetic_network
from lifeline.validation import InvalidInput

INF = float("inf")


def tiny():
    # 0-1 (5), 1-3 (5), 0-2 (1), 2-3 (1); penalty of 2 is 20
    roads = [Road(0, 0, 1, 5, 1), Road(1, 1, 3, 5, 1), Road(2, 0, 2, 1, 1), Road(3, 2, 3, 1, 1)]
    pen = [0, 0, 20, 0]
    return 4, roads, pen


def test_penalty_belongs_to_destination():
    V, roads, pen = tiny()
    adj = B.build_graph(V, roads, pen)
    d, _ = B.dijkstra(adj, 0)
    assert d[3] == 10            # via 1: 5+5, the route through 2 costs 1+20+1
    assert d[2] == 21            # entering 2 pays its penalty
    d2, _ = B.dijkstra(adj, 2)
    assert d2[0] == 1            # leaving 2 does not pay it: costs are directed


def test_unreachable_destination_returns_no_route():
    V, roads, pen = tiny()
    r = B.plan_route(V, roads, pen, 0, 3, closed=[1, 3])
    assert not r.ok and r.cost is None and r.path is None
    assert r.reachable == [0, 1, 2]


def test_source_equals_target():
    V, roads, pen = tiny()
    r = B.plan_route(V, roads, pen, 0, 0)
    assert r.cost == 0 and r.path == [0]


def test_bfs_levels_and_ascending_neighbours():
    # 0 connects to 2 and 1; both reach 3. Fewest-roads route to 3 must go via 1 (lower id).
    roads = [Road(0, 0, 2, 1, 1), Road(1, 0, 1, 50, 1), Road(2, 1, 3, 50, 1), Road(3, 2, 3, 1, 1)]
    adj = B.build_graph(4, roads, [0, 0, 0, 0])
    hops, par, order = B.bfs(adj, 0)
    assert order == [0, 1, 2, 3] and hops == [0, 1, 1, 2]
    assert B.path_to(par, 0, 3) == [0, 1, 3]
    d, p = B.dijkstra(adj, 0)
    assert B.path_to(p, 0, 3) == [0, 2, 3] and d[3] == 2


@pytest.mark.parametrize("bad", [
    lambda: B.build_graph(2, [Road(0, 0, 5, 1, 1)], [0, 0]),
    lambda: B.build_graph(2, [Road(0, 0, 1, 0, 1)], [0, 0]),
    lambda: B.build_graph(2, [Road(0, 0, 1, 3, 1)], [0]),
    lambda: B.build_graph(2, [Road(0, 1, 1, 3, 1)], [0, 0]),
    lambda: B.dijkstra(B.build_graph(2, [Road(0, 0, 1, 3, 1)], [0, 0]), 7),
])
def test_invalid_network(bad):
    with pytest.raises(InvalidInput):
        bad()


def test_random_graphs_against_floyd():
    rng = random.Random(35)
    for t in range(25):
        V, roads, pen = synthetic_network(rng.randint(2, 18), 35, extra_per_node=rng.random(), tag=t)
        closed = set(rng.sample([r.no for r in roads], k=min(len(roads), rng.randint(0, 4))))
        D = ref.floyd(V, roads, pen, closed)
        adj = B.build_graph(V, roads, pen, closed)
        d1, p1 = B.dijkstra(adj, 0)
        d2, _ = B.bellman_ford(adj, 0)
        assert d1 == D[0] == d2
        for v in range(V):
            if d1[v] < INF:
                assert B.path_cost(adj, B.path_to(p1, 0, v)) == d1[v]  # route uses open roads


def test_dijkstra_equals_bellman_ford_on_every_case(ds):
    for c in ds.cases():
        for closed in ([], c.all_wave_roads()):
            adj = B.build_graph(c.V, c.roads, c.penalty, closed)
            assert B.dijkstra(adj, 0)[0] == B.bellman_ford(adj, 0)[0], c.case_id


@pytest.mark.parametrize("k", [0, 1])
def test_trap_48_fewest_roads_much_costlier(ds, traps, k):
    c = ds.case(traps[48][k])
    ratios = []
    for t in c.targets:
        r = B.plan_route(c.V, c.roads, c.penalty, 0, t)
        ratios.append(r.bfs_cost / r.cost)
    assert max(ratios) >= 1.5


def test_landslide_union_of_waves_cuts_a_target(ds):
    for c in ds.cases():
        if c.scenario == 5 and c.case_no < 46:
            unreachable = [t for t in c.targets
                           if not B.plan_route(c.V, c.roads, c.penalty, 0, t, closed=c.all_wave_roads()).ok]
            assert unreachable, c.case_id
