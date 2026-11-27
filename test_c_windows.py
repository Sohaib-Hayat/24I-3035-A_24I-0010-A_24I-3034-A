import random

import pytest

import reference_impl as ref
from lifeline.loader import Window
from lifeline.modules import c_windows as C
from lifeline.validation import InvalidInput


def W(*spec):
    return [Window(i + 1, s, f, v) for i, (s, f, v) in enumerate(spec)]


def test_touching_windows_are_compatible():
    ws = W((0, 10, 1), (10, 20, 1), (20, 30, 1))
    assert C.earliest_finish(ws).count == 3
    assert C.weighted_dp(ws).value == 3


def test_empty_and_single():
    assert C.earliest_finish([]).count == 0
    assert C.weighted_dp([]).value == 0
    assert C.weighted_dp(W((5, 6, 9))).chosen == [1]


def test_count_and_value_objectives_differ():
    ws = W((0, 100, 50), (0, 10, 1), (10, 20, 1), (20, 30, 1))
    assert C.earliest_finish(ws).count == 3
    v = C.weighted_dp(ws)
    assert v.value == 50 and v.chosen == [1]


def test_value_greedy_is_not_optimal():
    ws = W((0, 10, 6), (5, 15, 10), (10, 20, 6))
    assert C.greedy_value(ws).value == 10
    assert C.weighted_dp(ws).value == 12


@pytest.mark.parametrize("bad", [W((5, 5, 1)), W((6, 5, 1)), [Window(1, 0, 5, 1), Window(1, 6, 9, 1)], [Window(1, 0, 5.5, 1)]])
def test_invalid_windows(bad):
    with pytest.raises(InvalidInput):
        C.weighted_dp(bad)


def _compatible(sel, ws):
    by = {w.id: w for w in ws}
    s = sorted((by[i] for i in sel), key=lambda w: w.start)
    return all(a.finish <= b.start for a, b in zip(s, s[1:]))


def test_random_against_reference():
    rng = random.Random(35)
    for _ in range(60):
        n = rng.randint(0, 11)
        ws = []
        for i in range(n):
            s = rng.randint(0, 60)
            ws.append(Window(i + 1, s, s + rng.randint(1, 25), rng.randint(1, 100)))
        c = C.earliest_finish(ws)
        v = C.weighted_dp(ws)
        assert c.count == ref.windows(ws, "count") == C.exhaustive(ws, "count").count
        assert v.value == ref.windows(ws, "value") == C.exhaustive(ws, "value").value
        for r in (c, v, C.greedy_value(ws)):
            assert _compatible(r.chosen, ws)


def test_tier_s_claims(ds):
    for c in ds.cases("S"):
        assert C.earliest_finish(c.windows).count == c.claims["window_count_opt"], c.case_id
        assert C.weighted_dp(c.windows).value == c.claims["window_value_opt"], c.case_id


def test_large_cases_invariants(ds):
    for cid in ("35-40", "35-45", "35-48"):
        ws = ds.case(cid).windows
        for r in (C.earliest_finish(ws), C.weighted_dp(ws), C.greedy_value(ws)):
            assert _compatible(r.chosen, ws)
        assert C.weighted_dp(ws).value >= C.greedy_value(ws).value


def test_day_availability_rule():
    ws = W(*[(i, i + 1, 1) for i in range(10)])
    avail = C.available_on_day(ws, 3)
    assert [w.id for w in ws if w not in avail] == [2, 7]
