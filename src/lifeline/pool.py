"""Samples, pools and synthetic networks exactly as in Section 4.3.

* sample(ds, tier, N, s): cases of that tier at positions s mod 7, s mod 7 + 7, ...
  in master order, first N of them.
* pool_*: join the same data of consecutive master cases and renumber ids from 1.
* synthetic_network(V, extra, s): random spanning tree + extra roads, minutes
  uniform 1..60, penalties from {0,1,2,4,6} (cable uniform 1..100, our choice,
  documented in README since 4.3 does not fix it).

Every random choice uses random.Random seeded from the group seed s and the
requested size, so every instance is reproducible.
"""
import random

from .loader import Crate, Road, Window, Alarm

PENALTIES = [0, 1, 2, 4, 6]


def sample(ds, tier, N, s):
    ids = ds.case_ids(tier)
    pos = list(range(s % 7, len(ids), 7))[:N]
    return [ids[p] for p in pos]


def consecutive(ds, start_cid=None):
    """Master-order case ids starting at start_cid (default: first case), cycling."""
    order = ds.case_ids()
    i = 0 if start_cid is None else order.index(start_cid)
    while True:
        yield order[i % len(order)]
        i += 1


def pool_crates(ds, n, start_cid=None):
    out = []
    for cid in consecutive(ds, start_cid):
        for c in ds.case(cid).crates:
            out.append(Crate(len(out) + 1, c.cat, c.weight, c.value, c.expiry, c.serial))
            if len(out) == n:
                return out
        if len(out) > 10 ** 7:
            break
    return out


def pool_windows(ds, n, start_cid=None):
    out = []
    for i, cid in enumerate(consecutive(ds, start_cid)):
        sh = 1440 * i
        for w in ds.case(cid).windows:
            out.append(Window(len(out) + 1, w.start + sh, w.finish + sh, w.value))
            if len(out) == n:
                return out
    return out


def pool_alarms(ds, n, start_cid=None):
    out = []
    offset = 0
    for cid in consecutive(ds, start_cid):
        al = ds.case(cid).alarms
        if not al:
            continue
        for a in al:
            out.append(Alarm(len(out) + 1, a.tick + offset, a.priority))
            if len(out) == n:
                return out
        offset = out[-1].tick + 1  # next case starts after the last tick of the previous one
    return out


def pool_sites(ds, n, start_cid=None):
    out = []
    for i, cid in enumerate(consecutive(ds, start_cid)):
        dx, dy = 1000 * (i % 100), 1000 * (i // 100)
        for (x, y) in ds.case(cid).sites:
            out.append((x + dx, y + dy))
            if len(out) == n:
                return out
    return out


def pool_log(ds, n, start_cid=None):
    parts = []
    total = 0
    for cid in consecutive(ds, start_cid):
        t = ds.case(cid).log
        parts.append(t)
        total += len(t) + 1
        if total >= n:
            break
    return "_".join(parts)[:n]


def pool_list(ds, n, attr, start_cid=None):
    """Generic append-pool for integer lists (pipeline dims, drum prices, rations, serials)."""
    out = []
    for cid in consecutive(ds, start_cid):
        out.extend(getattr(ds.case(cid), attr))
        if len(out) >= n:
            return out[:n]
    return out


def corridor_network(V, s, detours_per_node=0.02):
    """Landslide-corridor shape (our extension for experiment B3, seeded from s):
    a single path through the locations in a random order (HQ = location 0 at one end)
    plus about detours_per_node*V short local detours joining locations at most 5
    steps apart along the path. Minutes 1..60, penalties from {0,1,2,4,6}, cable 1..100."""
    rng = random.Random(s * 999983 + V * 13 + 7)
    order = [0] + rng.sample(range(1, V), V - 1)
    pairs = set()
    roads = []

    def add(u, v):
        if u > v:
            u, v = v, u
        if u == v or (u, v) in pairs:
            return False
        pairs.add((u, v))
        roads.append(Road(len(roads), u, v, rng.randint(1, 60), rng.randint(1, 100)))
        return True

    for a, b in zip(order, order[1:]):
        add(a, b)
    want = V - 1 + int(detours_per_node * V)
    while len(roads) < want:
        i = rng.randrange(V - 2)
        j = min(V - 1, i + rng.randint(2, 5))
        add(order[i], order[j])
    penalty = [0] + [rng.choice(PENALTIES) for _ in range(V - 1)]
    return V, roads, penalty


def synthetic_network(V, s, extra_per_node=1.0, tag=0):
    """Connected graph: random spanning tree (V-1 roads) + about extra_per_node*V extra roads."""
    rng = random.Random(s * 1000003 + V * 7 + tag)
    perm = list(range(1, V))
    rng.shuffle(perm)
    nodes = [0]
    pairs = set()
    roads = []

    def add(u, v):
        if u > v:
            u, v = v, u
        if u == v or (u, v) in pairs:
            return False
        pairs.add((u, v))
        roads.append(Road(len(roads), u, v, rng.randint(1, 60), rng.randint(1, 100)))
        return True

    for x in perm:  # random recursive tree: attach each new node to a random earlier node
        add(rng.choice(nodes), x)
        nodes.append(x)
    want = V - 1 + int(extra_per_node * V)
    max_e = V * (V - 1) // 2
    want = min(want, max_e)
    while len(roads) < want:
        add(rng.randrange(V), rng.randrange(V))
    penalty = [0] + [rng.choice(PENALTIES) for _ in range(V - 1)]
    return V, roads, penalty
