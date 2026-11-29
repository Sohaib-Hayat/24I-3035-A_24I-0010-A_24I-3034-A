"""Module D - Emergency queue.

At tick t every alarm with tick <= t that has not been released is present.
Exactly one alarm is released per tick (none if nothing is present): the most
urgent one, where urgency = priority descending, then tick ascending, then
alarm_id ascending. The simulation runs until every alarm is released.

primary  : heap   - own binary heap keyed (-priority, tick, id), O(log n) per op
baseline : scan   - unsorted pending list, linear scan for the most urgent,
                    removal by moving the last element into the hole, O(n) per release

Both produce the identical release order (tested). Operation counts (Queues):
key comparisons and element moves (the scan's move of the last element = 1 move).
"""
from ..core.heap import BinaryHeap
from ..core.util import NO_DEADLINE
from ..validation import check_alarms


class QueueResult:
    def __init__(self, releases, max_backlog, algorithm):
        self.releases = releases          # list of (tick_released, alarm_id)
        self.max_backlog = max_backlog
        self.algorithm = algorithm

    def waits(self, alarms):
        arrive = {a.id: a.tick for a in alarms}
        return [t - arrive[i] for (t, i) in self.releases]

    def summary(self, alarms):
        w = self.waits(alarms)
        pr = {a.id: a.priority for a in alarms}
        urgent = [x for (t, i), x in zip(self.releases, w) if pr[i] >= 9]
        return {
            "released": len(self.releases),
            "last_tick": self.releases[-1][0] if self.releases else None,
            "mean_wait": (sum(w) / len(w)) if w else 0.0,
            "max_wait": max(w) if w else 0,
            "mean_wait_p9plus": (sum(urgent) / len(urgent)) if urgent else 0.0,
            "max_backlog": self.max_backlog,
        }


def _urgency_key(a):
    return (-a.priority, a.tick, a.id)


def run_heap(alarms, stats=None, deadline=NO_DEADLINE):
    check_alarms(alarms)
    h = BinaryHeap()
    n = len(alarms)
    i = 0
    t = 0
    out = []
    max_backlog = 0
    while i < n or len(h):
        if not len(h) and i < n and alarms[i].tick > t:
            t = alarms[i].tick  # idle ticks: nothing present, nothing released
        while i < n and alarms[i].tick <= t:
            a = alarms[i]
            h.push((-a.priority, a.tick, a.id))
            i += 1
        if len(h) > max_backlog:
            max_backlog = len(h)
        _, _, aid = h.pop()
        out.append((t, aid))
        t += 1
        if (t & 4095) == 0:
            deadline.check()
    if stats is not None:
        stats.update(h.stats())
    return QueueResult(out, max_backlog, "binary-heap")


def run_scan(alarms, stats=None, deadline=NO_DEADLINE):
    check_alarms(alarms)
    pend = []
    n = len(alarms)
    i = 0
    t = 0
    out = []
    comps = moves = 0
    max_backlog = 0
    while i < n or pend:
        if not pend and i < n and alarms[i].tick > t:
            t = alarms[i].tick
        while i < n and alarms[i].tick <= t:
            a = alarms[i]
            pend.append((-a.priority, a.tick, a.id))
            moves += 1
            i += 1
        if len(pend) > max_backlog:
            max_backlog = len(pend)
        b = 0
        for j in range(1, len(pend)):
            comps += 1
            if pend[j] < pend[b]:
                b = j
        best = pend[b]
        last = pend.pop()
        if b < len(pend):
            pend[b] = last
            moves += 1
        out.append((t, best[2]))
        t += 1
        if (t & 1023) == 0:
            deadline.check()
    if stats is not None:
        stats.update(comparisons=comps, moves=moves, queue_ops=n * 2)
    return QueueResult(out, max_backlog, "linear-scan")


def with_extra_alarms(alarms, extra):
    """Campaign: add alarms (priority) at tick 0. New ids continue after the
    largest id, so the tie rule stays a total order. Returns a new list sorted
    by tick (stable, so the added tick-0 alarms come after existing tick-0 ones)."""
    from ..loader import Alarm
    nxt = max((a.id for a in alarms), default=0) + 1
    add = []
    for pr in extra:
        add.append(Alarm(nxt, 0, pr))
        nxt += 1
    zero = [a for a in alarms if a.tick == 0]
    rest = [a for a in alarms if a.tick > 0]
    return zero + add + rest
