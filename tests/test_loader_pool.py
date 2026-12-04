"""Data loader (master dataset), sampling and pooling (Section 4.3) and malformed data files."""
import csv
import os

import pytest

from lifeline.loader import load, load_csv_dir, SHEETS, MASTER_EXTRA, DataError, verify_checksums
from lifeline import pool, selection

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ---------------------------------------------------------------- the master dataset itself

def test_master_release_counts(master):
    # numbers stated in the release README of master_release_v1
    assert master.version == "master_release_v1"
    assert len(master.case_ids()) == 3622
    assert [len(master.case_ids(t)) for t in "SMLX"] == [1429, 1461, 440, 292]


def test_master_checksums_match_release():
    chk = verify_checksums(os.path.join(ROOT, "data", "master_v1"))
    if chk is None:
        pytest.skip("CHECKSUMS.txt not present")
    assert len(chk) == 20 and all(ok for _, ok in chk), [n for n, ok in chk if not ok]


def test_every_case_row_follows_the_tier_and_scenario_rules(master):
    for cid in master.case_ids():
        row = master.case_row(cid)
        case_no, tier, scenario = row[2], row[3], row[4]
        assert scenario == (case_no % 6) + 1, cid
        assert tier == ("S" if case_no < 20 else "M" if case_no < 40 else "L" if case_no < 46 else "X"), cid
        assert cid.endswith("-%02d" % case_no), cid


def test_case_fields_consistent(ds):
    for c in ds.cases():
        assert c.V == len(c.penalty) == len(c.loc_type)
        assert c.loc_type[0] == "D" and c.penalty[0] == 0, c.case_id
        assert sorted(c.tour) == list(range(len(c.sites))), c.case_id
        assert c.group_no is not None and c.report_pairs and (c.report_a, c.report_b) == c.report_pairs[0]
        assert (c.claims is not None) == (c.tier == "S"), c.case_id


def test_lazy_rows_equal_a_full_scan(master):
    # the byte index must return exactly the rows a plain csv scan finds for a case
    cid = selection.samples(master)["M"][0]
    with open(os.path.join(master.source, "roads.csv"), newline="", encoding="utf-8") as f:
        rd = csv.reader(f)
        next(rd)
        want = [tuple(int(x) for x in r[1:6]) for r in rd if r[0] == cid]
    got = [(r.no, r.u, r.v, r.minutes, r.cable) for r in master.case(cid).roads]
    assert got == sorted(want)


def test_our_iteration1_cases_are_in_the_master_unchanged(master):
    xp = os.path.join(ROOT, "data", "cases.xlsx")
    if not os.path.exists(xp):
        pytest.skip("cases.xlsx not present")
    own = load(xp)
    for cid in ("35-00", "35-27", "35-46"):
        a, b = own.case(cid), master.case(cid)
        for k in ("crates", "roads", "penalty", "waves", "windows", "alarms", "log", "sites", "claims"):
            assert getattr(a, k) == getattr(b, k), (cid, k)


def test_wave_mapping_wraps(ds):
    for c in ds.cases("S"):
        k = len(c.waves)
        if k >= 2:
            assert c.wave_roads(0) == c.wave_roads(k)
            assert c.wave_roads(1) == c.waves[list(c.waves)[1]]
            return
    pytest.skip("no sample case with two waves")


# ---------------------------------------------------------------- samples and pools (Section 4.3)

def test_sample_positions(master):
    for s in (35, 36):
        for t in "SMLX":
            ids = master.case_ids(t)
            assert pool.sample(master, t, 3, s) == [ids[s % 7], ids[s % 7 + 7], ids[s % 7 + 14]]
    assert pool.sample(master, "S", 3, 35) == ["1-00", "1-07", "1-14"]   # s mod 7 = 0


def test_selection_is_deterministic_and_traps_are_traps(master):
    p1, p2 = selection.picks(master), selection.picks(master)
    assert p1 == p2
    for k in (46, 47, 48, 49):
        assert master.case_row(p1["trap%d" % k])[2] == k
    tiers = [master.case_row(c)[3] for c in p1["campaign"]]
    assert "L" in tiers and "X" in tiers and len(p1["campaign"]) >= 5


def test_pool_windows_shift_and_renumber(master):
    start = selection.samples(master)["S"][0]
    nxt = master.case_ids()[master.case_ids().index(start) + 1]
    n0 = len(master.case(start).windows)
    w = pool.pool_windows(master, n0 + 3, start)
    assert [x.id for x in w] == list(range(1, n0 + 4))
    assert w[n0].start == master.case(nxt).windows[0].start + 1440


def test_pool_alarms_ticks_never_decrease(master):
    al = pool.pool_alarms(master, 2000, selection.samples(master)["S"][0])
    assert all(a.tick <= b.tick for a, b in zip(al, al[1:]))
    assert [a.id for a in al] == list(range(1, 2001))


def test_pool_sites_shift(master):
    start = selection.samples(master)["S"][0]
    nxt = master.case_ids()[master.case_ids().index(start) + 1]
    n0 = len(master.case(start).sites)
    s = pool.pool_sites(master, n0 + 1, start)
    x, y = master.case(nxt).sites[0]
    assert s[n0] == (x + 1000, y)


def test_pool_log_joined_by_underscore(master):
    start = selection.samples(master)["S"][0]
    a = master.case(start).log
    t = pool.pool_log(master, len(a) + 5, start)
    assert t[:len(a)] == a and t[len(a)] == "_"


def test_synthetic_network_connected_and_reproducible():
    V, roads, pen = pool.synthetic_network(300, 35)
    V2, roads2, pen2 = pool.synthetic_network(300, 35)
    assert roads == roads2 and pen == pen2
    parent = list(range(V))

    def f(x):
        while parent[x] != x:
            x = parent[x]
        return x
    for r in roads:
        parent[f(r.u)] = f(r.v)
        assert 1 <= r.minutes <= 60 and r.u < r.v
    assert len({f(i) for i in range(V)}) == 1
    assert set(pen) <= {0, 1, 2, 4, 6}


# ---------------------------------------------------------------- malformed input files

def _write_csv_dir(tmp_path, master, mutate=None, extra=True):
    d = tmp_path / "master"
    d.mkdir()
    ids = selection.samples(master)["S"][:2]
    for name, cols in SHEETS.items():
        cols = list(cols) + (MASTER_EXTRA if extra else [])
        rows = []
        for cid in ids:
            src = [master.case_row(cid)] if name == "cases" else master.rows(name, cid)
            for r in src:
                rows.append(list(r) + ([cid.split("-")[0], cid] if extra else []))
        if mutate:
            cols, rows = mutate(name, cols, rows)
        with open(d / (name + ".csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(cols)
            w.writerows(rows)
    return str(d), ids


@pytest.mark.parametrize("extra", [True, False])
def test_csv_master_layout_loads(tmp_path, master, extra):
    p, ids = _write_csv_dir(tmp_path, master, extra=extra)
    (tmp_path / "master" / "VERSION").write_text("v-test\n")
    m = load(p)
    assert m.case_ids() == ids and m.version == "v-test"
    assert m.case(ids[0]).log == master.case(ids[0]).log
    assert m.case(ids[1]).roads == master.case(ids[1]).roads


def test_csv_renamed_header_rejected(tmp_path, master):
    def mut(name, cols, rows):
        if name == "roads":
            cols[4] = "mins"
        return cols, rows
    with pytest.raises(DataError):
        load_csv_dir(_write_csv_dir(tmp_path, master, mut)[0])


def test_csv_non_integer_rejected(tmp_path, master):
    def mut(name, cols, rows):
        if name == "crates":
            rows[0][3] = "heavy"
        return cols, rows
    p, ids = _write_csv_dir(tmp_path, master, mut)
    with pytest.raises(DataError):
        load_csv_dir(p).case(ids[0])   # rows are parsed when the case is first used


def test_csv_rows_of_a_case_split_apart_rejected(tmp_path, master):
    def mut(name, cols, rows):
        if name == "crates" and len(rows) > 2:
            rows = rows[1:] + rows[:1]   # first row of case 1 moved behind case 2
        return cols, rows
    with pytest.raises(DataError):
        load_csv_dir(_write_csv_dir(tmp_path, master, mut)[0])


def test_unknown_case_rejected(master):
    with pytest.raises(KeyError):
        master.case("99-99")


def test_missing_source_rejected(tmp_path):
    with pytest.raises(DataError):
        load(str(tmp_path / "nothing.xlsx"))
