import random

import pytest

import reference_impl as ref
from lifeline.modules import e_radio as E
from lifeline.validation import InvalidInput

ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-"


def test_overlapping_occurrences():
    assert E.kmp_search("AAAA", "AA") == [0, 1, 2]
    assert E.naive_search("AAAA", "AA") == [0, 1, 2]
    assert E.kmp_search("ABABABA", "ABA") == [0, 2, 4]


def test_pattern_longer_than_text_and_empty_text():
    assert E.kmp_search("AB", "ABC") == []
    assert E.naive_search("AB", "ABC") == []
    assert E.kmp_search("", "A") == []


@pytest.mark.parametrize("bad", [("abc", "A"), ("ABC", ""), ("AB C", "A"), (None, "A")])
def test_invalid_search(bad):
    with pytest.raises(InvalidInput):
        E.kmp_search(*bad)


def test_prefix_function():
    assert E.prefix_function("AABAACAABAA") == [0, 1, 0, 1, 2, 0, 1, 2, 3, 4, 5]


def test_random_search_against_reference():
    rng = random.Random(35)
    for _ in range(200):
        k = rng.randint(1, 4)
        t = "".join(rng.choice(ALPHA[:k]) for _ in range(rng.randint(0, 200)))
        p = "".join(rng.choice(ALPHA[:k]) for _ in range(rng.randint(1, 6)))
        assert E.kmp_search(t, p) == ref.find_all(t, p) == E.naive_search(t, p)


def test_stored_pattern_counts(ds):
    for c in ds.cases():
        for no, p, cnt in c.patterns:
            assert len(E.kmp_search(c.log, p)) == cnt, (c.case_id, no)


@pytest.mark.parametrize("k", [0, 1])
def test_trap_49_kmp_linear_naive_not(ds, traps, k):
    c = ds.case(traps[49][k])
    n = len(c.log)
    p = c.patterns[-1][1]  # length 40
    s1, s2 = {}, {}
    a = E.kmp_search(c.log, p, s1)
    b = E.naive_search(c.log, p, s2)
    assert a == b
    assert s1["char_comparisons"] <= 2 * n
    assert s2["char_comparisons"] > 5 * s1["char_comparisons"]


def test_edit_distance_known():
    assert E.edit_distance("KITTEN", "SITTING")[0] == 3
    assert E.edit_distance("", "ABC")[0] == 3
    assert E.edit_distance("ABC", "")[0] == 3
    assert E.edit_distance("SAME", "SAME")[0] == 0


def test_edit_script_contract():
    rng = random.Random(35)
    for _ in range(100):
        a = "".join(rng.choice("ABC") for _ in range(rng.randint(0, 15)))
        b = "".join(rng.choice("ABC") for _ in range(rng.randint(0, 15)))
        d, sc = E.edit_distance(a, b)
        assert d == ref.edit_distance(a, b)
        assert E.script_cost(sc) == d
        assert E.apply_script(a, b, sc) == b
        assert sum(1 for s in sc if s[0] != "I") == len(a)  # every symbol of a kept, replaced or deleted once


def test_reports_within_edit_bound(ds):
    for c in ds.cases():
        d, sc = E.edit_distance(c.report_a, c.report_b)
        assert d <= c.edit_bound and E.apply_script(c.report_a, c.report_b, sc) == c.report_b


def test_huffman_optimal_and_prefix_free():
    rng = random.Random(35)
    for _ in range(50):
        k = rng.randint(1, 38)
        t = "".join(rng.choice(ALPHA[:k]) for _ in range(rng.randint(1, 400)))
        code, bits = E.huffman(t)
        assert E.is_prefix_free(code)
        assert bits == ref.huffman_cost(t)
        assert E.decode(E.encode(t, code), code) == t


def test_huffman_single_symbol_and_empty():
    code, bits = E.huffman("QQQQ")
    assert code == {"Q": "0"} and bits == 4
    assert E.huffman("") == ({}, 0)


def test_huffman_beats_fixed_on_outbreak_logs(ds):
    for c in ds.cases():
        if c.scenario == 6 and c.case_no < 46:
            _, bits = E.huffman(c.log)
            assert bits < 0.9 * E.fixed_code(c.log)[1], c.case_id
