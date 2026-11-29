import random

import pytest

import reference_impl as ref
from lifeline.core.heap import BinaryHeap
from lifeline.loader import Alarm
from lifeline.modules import d_queue as D
from lifeline.validation import InvalidInput


def test_urgency_order_and_ties():
    al = [Alarm(1, 0, 5), Alarm(2, 0, 9), Alarm(3, 0, 9), Alarm(4, 1, 10), Alarm(5, 1, 9)]
    r = D.run_heap(al)
    # tick 0: 2 (p9, id 2 before 3); tick 1: 4 (p10); tick 2: 3 (p9, tick 0) before 5 (p9, tick 1)
    assert r.releases == [(0, 2), (1, 4), (2, 3), (3, 5), (4, 1)]
    assert D.run_scan(al).releases == r.releases


def test_idle_gap_and_empty_queue():
    assert D.run_heap([]).releases == []
    al = [Alarm(1, 0, 3), Alarm(2, 10, 3)]
    assert D.run_heap(al).releases == [(0, 1), (10, 2)]  # nothing released on idle ticks


def test_alarm_not_released_before_arrival():
    al = [Alarm(1, 0, 1), Alarm(2, 0, 1), Alarm(3, 1, 10)]
    r = D.run_heap(al)
    assert r.releases == [(0, 1), (1, 3), (2, 2)]


@pytest.mark.parametrize("bad", [
    [Alarm(1, 5, 3), Alarm(2, 4, 3)], [Alarm(1, 0, 11)], [Alarm(1, 0, 0)], [Alarm(1, -1, 3)], [Alarm(1, 0, 3), Alarm(1, 0, 3)],
])
def test_invalid_alarms(bad):
    with pytest.raises(InvalidInput):
        D.run_heap(bad)


def test_random_against_reference():
    rng = random.Random(35)
    for _ in range(40):
        al = []
        t = 0
        for i in range(rng.randint(0, 120)):
            t += rng.choice([0, 0, 1, 1, 2, 5])
            al.append(Alarm(i + 1, t, rng.randint(1, 10)))
        exp = ref.queue_order(al)
        assert D.run_heap(al).releases == exp
        assert D.run_scan(al).releases == exp


def test_real_cases_heap_equals_scan(ds):
    for cid in ("35-02", "35-23", "35-41", "35-49"):
        al = ds.case(cid).alarms
        a = D.run_heap(al)
        assert a.releases == D.run_scan(al).releases
        assert len(a.releases) == len(al)


def test_extra_alarm_added_at_tick_zero(ds):
    al = ds.case("35-03").alarms
    al2 = D.with_extra_alarms(al, [10])
    new = [a for a in al2 if a.id == max(x.id for x in al) + 1][0]
    assert new.tick == 0 and new.priority == 10 and len(al2) == len(al) + 1
    rel = D.run_heap(al2).releases
    # a priority-10 alarm present at tick 0 is released before any lower-priority alarm
    assert all(rid != new.id for t, rid in rel if t > max(1, sum(1 for a in al if a.tick == 0 and a.priority == 10)))


def test_heap_counts_and_order():
    h = BinaryHeap()
    xs = [5, 3, 8, 1, 9, 2, 7]
    for x in xs:
        h.push(x)
    assert [h.pop() for _ in xs] == sorted(xs)
    assert h.comparisons > 0 and h.moves > 0
    with pytest.raises(IndexError):
        h.pop()
