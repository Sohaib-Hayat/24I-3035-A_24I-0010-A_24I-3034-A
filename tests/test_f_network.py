import random

import pytest

import reference_impl as ref
from lifeline.loader import Road
from lifeline.modules import f_network as F
from lifeline.pool import synthetic_network
from lifeline.validation import InvalidInput


def is_spanning_tree(res, V, roads, closed, reach_count):
    by = {r.no: r for r in roads}
    if len(res.roads) != reach_count - 1 or any(n in set(closed) for n in res.roads):
        return False
    parent = list(range(V))

    def f(x):
        while parent[x] != x:
            x = parent[x]
        return x
    for n in res.roads:
        a, b = f(by[n].u), f(by[n].v)
        if a == b:
            return False
        parent[a] = b
    return True


def test_small_known():
    roads = [Road(0, 0, 1, 1, 4), Road(1, 1, 2, 1, 1), Road(2, 0, 2, 1, 2), Road(3, 2, 3, 1, 7)]
    r = F.kruskal(4, roads, [0] * 4)
    assert r.roads == [1, 2, 3] and r.cost == 10 and r.covered == 4


def test_disconnected_by_closures_links_only_reachable():
    roads = [Road(0, 0, 1, 1, 4), Road(1, 1, 2, 1, 1), Road(2, 2, 3, 1, 2)]
    r = F.kruskal(4, roads, [0] * 4, closed=[1])
    assert r.covered == 2 and r.roads == [0] and r.cost == 4
    p = F.prim_heap(4, roads, [0] * 4, closed=[1])
    assert p.cost == 4 and p.covered == 2


def test_isolated_hq():
    roads = [Road(0, 1, 2, 1, 4)]
    r = F.kruskal(3, roads, [0] * 3)
    assert r.covered == 1 and r.roads == [] and r.cost == 0


def test_invalid():
    with pytest.raises(InvalidInput):
        F.kruskal(2, [Road(0, 0, 3, 1, 1)], [0, 0])


def test_random_against_bruteforce():
    rng = random.Random(35)
    for t in range(30):
        V, roads, pen = synthetic_network(rng.randint(2, 7), 35, extra_per_node=rng.random() * 1.5, tag=t)
        k = F.kruskal(V, roads, pen)
        p = F.prim_heap(V, roads, pen)
        assert k.cost == p.cost == ref.mst_cost_bruteforce(V, roads)
        assert is_spanning_tree(k, V, roads, [], V)


def test_all_cases_kruskal_equals_prim(ds):
    for c in ds.cases():
        for closed in ([], c.wave_roads(0), c.all_wave_roads()):
            k = F.kruskal(c.V, c.roads, c.penalty, closed)
            p = F.prim_heap(c.V, c.roads, c.penalty, closed)
            assert k.cost == p.cost and k.covered == p.covered, c.case_id
            assert is_spanning_tree(k, c.V, c.roads, closed, k.covered)
