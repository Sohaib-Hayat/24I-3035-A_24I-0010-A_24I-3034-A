import random

import pytest

import reference_impl as ref
from lifeline.modules import i_nearest as I
from lifeline.validation import InvalidInput


def test_known_pair():
    pts = [(0, 0), (10, 10), (3, 4), (11, 10)]
    assert I.closest_pair_dc(pts) == (1, 1, 3) == I.closest_pair_brute(pts)


def test_tie_rule_smallest_pair():
    pts = [(0, 0), (5, 0), (10, 0), (15, 0)]  # three pairs at distance 25
    assert I.closest_pair_dc(pts) == (25, 0, 1) == I.closest_pair_brute(pts)


@pytest.mark.parametrize("bad", [[(1, 1)], [], [(1, 2, 3), (4, 5)], [(1.5, 2), (3, 4)]])
def test_invalid_points(bad):
    with pytest.raises(InvalidInput):
        I.closest_pair_dc(bad)


def test_random_against_reference():
    rng = random.Random(35)
    for _ in range(60):
        n = rng.randint(2, 120)
        span = rng.choice([5, 50, 1000])
        pts = list({(rng.randint(0, span), rng.randint(0, span)) for _ in range(n)})
        if len(pts) < 2:
            continue
        assert I.closest_pair_dc(pts) == ref.closest_pair(pts) == I.closest_pair_brute(pts)


def test_pooled_sites_agree(ds):
    from lifeline.pool import pool_sites
    pts = pool_sites(ds.full, 1500, ds.case_ids("S")[0])
    assert I.closest_pair_dc(pts) == I.closest_pair_brute(pts)


def test_karatsuba_against_python_int():
    rng = random.Random(35)
    for _ in range(60):
        a = str(rng.randint(1, 10 ** rng.randint(1, 400)))
        b = str(rng.randint(1, 10 ** rng.randint(1, 400)))
        assert I.karatsuba(a, b) == str(int(a) * int(b)) == I.schoolbook(a, b)


def test_zeros_and_leading_zeros():
    assert I.karatsuba("0", "12345") == "0"
    assert I.karatsuba("000123", "10") == "1230"
    assert I.karatsuba("9" * 100, "9" * 100) == str((10 ** 100 - 1) ** 2)


@pytest.mark.parametrize("bad", [("", "1"), ("12a", "3"), ("-5", "3"), (12, "3")])
def test_invalid_numbers(bad):
    with pytest.raises(InvalidInput):
        I.karatsuba(*bad)


def test_serial_numbers_built_from_crates(ds):
    c = ds.case(ds.case_ids("S")[0])
    x, y = I.serial_numbers(c.crates)
    assert len(x) + len(y) == 8 * len(c.crates)
    assert I.karatsuba(x, y) == str(int(x) * int(y))
