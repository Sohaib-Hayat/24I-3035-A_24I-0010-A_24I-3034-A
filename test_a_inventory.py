import random

import pytest

import reference_impl as ref
from lifeline.core.sorting import merge_sort, quicksort_first_pivot
from lifeline.modules import a_inventory as A
from lifeline.validation import InvalidInput


def solve(ws, vs, cap, algo="dp"):
    ids = list(range(1, len(ws) + 1))
    if algo == "dp":
        return A.knapsack_dp(ids, ws, vs, cap)
    if algo == "greedy":
        return A.greedy_ratio(ids, ws, vs, cap)
    return A.exhaustive(ids, ws, vs, cap)


def test_textbook_example():
    r = solve([10, 20, 30], [60, 100, 120], 50)
    assert r.value == 220 and r.chosen == [2, 3]
    assert solve([10, 20, 30], [60, 100, 120], 50, "greedy").value == 160  # greedy is not optimal


def test_boundaries():
    assert solve([], [], 10).value == 0
    assert solve([5], [9], 0).chosen == []           # capacity 0: nothing fits
    assert solve([5], [9], 4).value == 0             # every crate too heavy (insufficient capacity)
    assert solve([5], [9], 5).value == 9             # exactly at capacity
    r = solve([1, 2, 3], [1, 1, 1], 100)
    assert r.chosen == [1, 2, 3]                     # everything fits


def test_each_crate_used_once():
    # one light valuable crate: an unbounded (wrong) DP would take it many times
    r = solve([1, 10], [10, 11], 10)
    assert r.value == 11 and r.chosen == [2]


@pytest.mark.parametrize("bad", [
    ([-1], [5], 3), ([0], [5], 3), ([2], [-5], 3), ([2], [5], -1), ([2.5], [5], 3), ([2, 3], [5], 3), ([2], [5], True),
])
def test_invalid_input(bad):
    with pytest.raises(InvalidInput):
        solve(*bad)


def test_random_against_reference():
    rng = random.Random(35)
    for _ in range(60):
        n = rng.randint(0, 11)
        ws = [rng.randint(1, 20) for _ in range(n)]
        vs = [rng.randint(10, 100) for _ in range(n)]
        cap = rng.randint(0, 60)
        best = ref.knapsack(ws, vs, cap)
        for algo in ("dp", "exhaustive"):
            r = solve(ws, vs, cap, algo)
            assert r.value == best
            assert r.weight <= cap and sum(ws[i - 1] for i in r.chosen) == r.weight
            assert sum(vs[i - 1] for i in r.chosen) == r.value
        g = solve(ws, vs, cap, "greedy")
        assert g.weight <= cap and g.value <= best


def test_tier_s_claims(ds):
    for c in ds.cases("S"):
        r = A.load_truck(c.crates, c.capacity)
        assert r.value == c.claims["cargo_opt"], c.case_id
        assert r.weight <= c.capacity


@pytest.mark.parametrize("k", [0, 1])
def test_trap_47_greedy_at_most_60_percent(ds, traps, k):
    c = ds.case(traps[47][k])
    dp = A.load_truck(c.crates, c.capacity, algorithm="dp")
    g = A.load_truck(c.crates, c.capacity, algorithm="greedy")
    assert g.value <= 0.6 * dp.value
    assert A.load_truck(c.crates, c.capacity, algorithm="exhaustive").value == dp.value if len(c.crates) <= 22 else True


def test_ratio_order_exact_and_tie_by_id():
    # 1/3 and 2/6 are equal fractions: tie must go to the lower id
    order = A.ratio_order([7, 3, 5], [3, 6, 2], [1, 2, 1])
    assert order == [2, 1, 0]  # 1/2 first, then 2/6 (id 3) before 1/3 (id 7)


def test_values_of_the_day_floor():
    from lifeline.loader import Crate
    cs = [Crate(1, 3, 2, 15, 0, 10000000), Crate(2, 0, 2, 15, 0, 10000001)]
    assert A.day_values(cs, {3: 2}) == [30, 15]
    assert A.day_values(cs, {0: (3, 2)}) == [15, 22]  # floor(15 * 1.5)


@pytest.mark.parametrize("k", [0, 1])
def test_trap_46_sorted_input_is_quicksort_worst_case(ds, traps, k):
    c = ds.case(traps[46][k])
    keys = [x.serial for x in c.crates]
    s1, s2 = {}, {}
    a = merge_sort(keys, lambda x, y: x < y, s1)
    b = quicksort_first_pivot(keys, lambda x, y: x < y, s2)
    assert a == b == sorted(keys)
    n = len(keys)
    mono = keys == sorted(keys) or keys == sorted(keys, reverse=True)
    if mono:
        assert s2["comparisons"] >= n * (n - 1) // 2 - n   # quadratic on dock order
        assert s2["max_stack_depth"] >= n // 2
    assert s1["comparisons"] <= n * (n.bit_length())
