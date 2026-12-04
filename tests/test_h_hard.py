import random

import pytest

import reference_impl as ref
from lifeline.core.util import Deadline, Timeout
from lifeline.modules import h_hard as H
from lifeline.validation import InvalidInput

ALL8 = [(a * 1, b * 2, c * 3) for a in (1, -1) for b in (1, -1) for c in (1, -1)]


def test_unsatisfiable_returns_none():
    assert H.dpll(3, ALL8) is None
    assert H.brute_sat(3, ALL8) is None


def test_satisfiable_small():
    cl = ALL8[:-1]
    s = H.dpll(3, cl)
    assert s is not None and H.verify_assignment(cl, s)


@pytest.mark.parametrize("bad", [(3, [(1, 2, 4)]), (3, [(1, 0, 2)]), (3, [()]), (2.5, [(1, 2)])])
def test_invalid_cnf(bad):
    with pytest.raises(InvalidInput):
        H.dpll(*bad)


def test_random_sat_against_reference():
    rng = random.Random(35)
    for _ in range(80):
        n = rng.randint(3, 10)
        m = rng.randint(1, 6 * n)
        cl = []
        for _ in range(m):
            vs = rng.sample(range(1, n + 1), 3)
            cl.append(tuple(v if rng.random() < 0.5 else -v for v in vs))
        exp = ref.sat_bruteforce(n, cl)
        for f in (H.dpll, H.brute_sat):
            s = f(n, cl)
            assert (s is not None) == exp
            if s is not None:
                assert H.verify_assignment(cl, s)


def test_every_case_safety_satisfiable(ds):
    for c in ds.cases():
        s = H.dpll(c.safety_vars, c.safety_rules)
        assert s is not None and H.verify_assignment(c.safety_rules, s), c.case_id


def test_subset_sum_none_and_found():
    assert H.subset_sum_dp([4, 6, 10], 3) is None
    assert H.brute_subset([4, 6, 10], 3) is None
    sel = H.subset_sum_dp([3, 34, 4, 12, 5, 2], 9)
    assert sum([3, 34, 4, 12, 5, 2][i] for i in sel) == 9
    assert H.subset_sum_dp([5], 0) == []


def test_random_subset_against_reference():
    rng = random.Random(35)
    for _ in range(80):
        vals = [rng.randint(1, 60) for _ in range(rng.randint(0, 12))]
        T = rng.randint(0, 200)
        exp = ref.subset_exists(vals, T)
        for f in (H.subset_sum_dp, H.brute_subset):
            sel = f(vals, T)
            assert (sel is not None) == exp
            if sel is not None:
                assert len(set(sel)) == len(sel) and sum(vals[i] for i in sel) == T


def test_rations_planted_target_reachable(ds):
    for c in ds.cases():
        sel = H.subset_sum_dp(c.rations, c.rations_target)
        assert sel is not None and sum(c.rations[i] for i in sel) == c.rations_target


def test_tour_exact_methods_agree():
    rng = random.Random(35)
    for _ in range(15):
        pts = [(rng.randint(0, 999), rng.randint(0, 999)) for _ in range(rng.randint(3, 8))]
        L, o = H.held_karp(pts)
        assert L == ref.tour_bruteforce(pts) == H.brute_tour(pts)[0]
        assert o[0] == 0 and sorted(o) == list(range(len(pts))) and H.tour_length(pts, o) == L


def test_tier_s_tour_and_cover_claims(ds):
    for c in ds.cases("S"):
        assert H.held_karp(c.sites)[0] == c.claims["tour_opt"], c.case_id
        assert len(H.min_cover(c.sensor_nodes, c.sensor_edges)) == c.claims["cover_min"], c.case_id


def test_two_opt_never_worse_than_nn(ds, P):
    for cid in P["tour_cases"]:
        pts = ds.case(cid).sites
        nn, o1 = H.nearest_neighbour(pts)
        L, o2 = H.nn_two_opt(pts)
        assert L <= nn and sorted(o2) == list(range(len(pts))) and o2[0] == 0


def test_cover_none_when_k_too_small():
    # triangle needs 2 nodes
    e = [(0, 1), (1, 2), (0, 2)]
    assert H.cover_bounded(3, e, 1) is None
    assert H.brute_cover(3, e, 1) is None
    assert len(H.cover_bounded(3, e, 2)) == 2


def test_random_cover_against_reference():
    rng = random.Random(35)
    for _ in range(40):
        n = rng.randint(2, 10)
        edges = list({(min(u, v), max(u, v)) for u, v in ((rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(1, 2 * n))) if u != v})
        best = ref.min_cover_size(n, edges)
        assert len(H.min_cover(n, edges)) == best
        c = H.cover_bounded(n, edges, best)
        assert c is not None and H.is_cover(edges, c) and len(c) <= best
        if best > 0:
            assert H.cover_bounded(n, edges, best - 1) is None
        ap = H.cover_2approx(n, edges)
        assert H.is_cover(edges, ap) and len(ap) <= 2 * best


def test_planted_covers_found(ds):
    for c in ds.cases():
        cv = H.cover_bounded(c.sensor_nodes, c.sensor_edges, c.sensor_k)
        assert cv is not None and len(cv) <= c.sensor_k and H.is_cover(c.sensor_edges, cv), c.case_id


def test_deadline_gives_dnf_not_wrong_answer():
    pts = [(i * 37 % 1000, i * 91 % 1000) for i in range(16)]
    with pytest.raises(Timeout):
        H.held_karp(pts, deadline=Deadline(0.0))
