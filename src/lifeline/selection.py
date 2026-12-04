"""Which master-dataset cases this group works on (Section 4.3, "Samples").

A sample of N cases of a tier is the cases of that tier at positions
s mod 7, s mod 7 + 7, s mod 7 + 14, ... in master order (pool.sample).
With our group seed s = 35, s mod 7 = 0, so every sample starts at the first
case of its tier in the master dataset.

Every case the CLI, the tests and the experiments use is chosen here by a fixed
rule from these samples, never typed in by hand, so a different seed or a new
master release gives a different but equally reproducible choice:

  * test set       : sample(S, 20) + sample(M, 20) + sample(L, 6) + sample(X, 8)
  * trap NN        : the first tier-X case at a sample position (s mod 7 + 7k) whose
                     case_no is NN (46 dock order, 47 best-looking crate,
                     48 shortest looks cheapest, 49 near miss)
  * campaign       : first tier-S sample case, first tier-M sample case of the
                     landslide scenario (5), first tier-L sample case of the
                     landslide scenario (else the first), the next tier-L sample
                     case, trap 47 and trap 48
  * other roles    : see picks() below.
"""
from collections import OrderedDict

from . import pool

GROUP_SEED = 35
SAMPLE_N = OrderedDict([("S", 20), ("M", 20), ("L", 6), ("X", 8)])
TRAPS = {46: "dock-order trap", 47: "best-looking-crate trap", 48: "shortest-looks-cheapest trap",
         49: "near-miss trap"}


def samples(ds, s=GROUP_SEED):
    return OrderedDict((t, pool.sample(ds, t, n, s)) for t, n in SAMPLE_N.items())


def sample_ids(ds, s=GROUP_SEED):
    out = []
    for ids in samples(ds, s).values():
        out += ids
    return out


def trap_case(ds, case_no, s=GROUP_SEED):
    ids = ds.case_ids("X")
    for p in range(s % 7, len(ids), 7):
        if ds.case_row(ids[p])[2] == case_no:
            return ids[p]
    for cid in ids:  # no sample position holds this trap: first one in master order
        if ds.case_row(cid)[2] == case_no:
            return cid
    raise KeyError("no trap case %d in the dataset" % case_no)


def _first(ds, ids, scenario=None, skip=()):
    for cid in ids:
        if cid in skip:
            continue
        if scenario is None or ds.case_row(cid)[4] == scenario:
            return cid
    return None


def _nearest_by(ds, ids, col, targets):
    """For each target value, the not-yet-chosen case whose column col is nearest (ties: master order)."""
    chosen = []
    for t in targets:
        best = None
        for cid in ids:
            if cid in chosen:
                continue
            d = abs(ds.case_row(cid)[col] - t)
            if best is None or d < best[0]:
                best = (d, cid)
        if best is not None:
            chosen.append(best[1])
    return sorted(chosen, key=lambda c: (ds.case_row(c)[col], ids.index(c)))


def picks(ds, s=GROUP_SEED):
    """Every named case role used by the CLI, tests and experiments."""
    sm = samples(ds, s)
    S_, M_, L_ = sm["S"], sm["M"], sm["L"]
    P = OrderedDict()
    for k in TRAPS:
        P["trap%d" % k] = trap_case(ds, k, s)
    l1 = _first(ds, L_, 5) or L_[0]
    l2 = _first(ds, L_, None, skip=(l1,))
    P["campaign"] = [S_[0], _first(ds, M_, 5) or M_[0], l1, l2, P["trap47"], P["trap48"]]
    P["module_samples"] = [S_[0], M_[1], P["trap46"]]
    # H1: real safety rules at about x1.4 steps of switch count (column 13 = safety_vars)
    P["sat_cases"] = _nearest_by(ds, S_ + M_ + L_, 13, [7, 10, 14, 20, 29, 41])
    # E5: Huffman on the radio logs of different scenarios (outbreak beacons are repetitive)
    P["huffman_cases"] = [c for c in (_first(ds, S_, 6), _first(ds, M_, 6), P["trap47"], _first(ds, S_, 3),
                                      P["trap49"]) if c]
    # H4b: real sensor graphs of growing size
    P["cover_cases"] = [M_[2], L_[1], L_[min(5, len(L_) - 1)], P["trap48"]]
    # tests that need larger cases
    P["large_cases"] = [L_[0], L_[min(5, len(L_) - 1)], P["trap48"]]
    P["queue_cases"] = [S_[2], M_[3], L_[1], P["trap49"]]
    P["chain_cases"] = [S_[0], M_[5], L_[1]]
    P["tour_cases"] = [L_[0], P["trap46"]]
    return P


class SampleView:
    """The dataset as seen by the tests: case() reaches every master case, but
    case_ids() and cases() iterate only this group's test set (sample_ids)."""

    def __init__(self, ds, ids):
        self.full = ds
        self.ids = list(ids)
        self.source, self.checksum, self.version = ds.source, ds.checksum, ds.version

    def case_ids(self, tier=None):
        if tier is None:
            return list(self.ids)
        return [c for c in self.ids if self.full.case_row(c)[3] == tier]

    def case_row(self, cid):
        return self.full.case_row(cid)

    def case(self, cid):
        return self.full.case(cid)

    def cases(self, tier=None):
        for cid in self.case_ids(tier):
            yield self.full.case(cid)

    def __len__(self):
        return len(self.ids)
