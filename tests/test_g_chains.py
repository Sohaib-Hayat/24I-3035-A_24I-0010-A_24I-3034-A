import random

import pytest

import reference_impl as ref
from lifeline.modules import g_chains as G
from lifeline.validation import InvalidInput


def test_clrs_chain():
    dims = [30, 35, 15, 5, 10, 20, 25]
    cost, expr = G.matrix_chain_dp(dims)
    assert cost == 15125
    assert expr == "((A1 (A2 A3)) ((A4 A5) A6))"
    assert G.chain_cost(dims, expr) == cost


def test_single_and_two_matrices():
    assert G.matrix_chain_dp([3, 4]) == (0, "A1")
    assert G.matrix_chain_dp([3, 4, 5])[0] == 60


def test_left_to_right_baseline():
    dims = [30, 35, 15, 5, 10, 20, 25]
    c, e = G.left_to_right(dims)
    assert c == G.chain_cost(dims, e) and c >= 15125


@pytest.mark.parametrize("bad", [[5], [5, 0, 3], [5, -1], [5, 2.0]])
def test_invalid_dims(bad):
    with pytest.raises(InvalidInput):
        G.matrix_chain_dp(bad)


def test_random_chain_against_reference():
    rng = random.Random(35)
    for _ in range(40):
        dims = [rng.randint(2, 100) for _ in range(rng.randint(2, 9))]
        c, e = G.matrix_chain_dp(dims)
        assert c == ref.chain_bruteforce(dims) == G.chain_cost(dims, e)


def test_clrs_rod():
    prices = [1, 5, 8, 9, 10, 17, 17, 20]
    assert G.drum_dp(prices)[0] == 22
    best, pieces = G.drum_dp(prices)
    assert sum(pieces) == 8 and sum(prices[p - 1] for p in pieces) == best


def test_drum_greedy_not_optimal():
    # best ratio is length 3 (8/3): greedy takes 3 + 1 = 9, optimum is 2 + 2 = 10
    prices = [1, 5, 8, 9]
    g, pieces = G.drum_greedy(prices)
    assert pieces == [1, 3] and g == 9 and G.drum_dp(prices)[0] == 10


def test_random_drum_against_reference():
    rng = random.Random(35)
    for _ in range(40):
        L = rng.randint(1, 14)
        prices = [rng.randint(1, 500) for _ in range(L)]
        best, pieces = G.drum_dp(prices)
        assert best == ref.drum_bruteforce(prices, L)
        assert sum(pieces) == L and sum(prices[p - 1] for p in pieces) == best
        g, gp = G.drum_greedy(prices)
        assert sum(gp) == L and g <= best


def test_tier_s_drum_claims(ds):
    for c in ds.cases("S"):
        assert G.drum_dp(c.drum_prices)[0] == c.claims["drum_opt"], c.case_id


def test_real_chains_verified(ds, P):
    for cid in P["chain_cases"]:
        dims = ds.case(cid).dims
        c, e = G.matrix_chain_dp(dims)
        assert G.chain_cost(dims, e) == c <= G.left_to_right(dims)[0]
