"""Integration tests: the seven-day campaign wires modules A, B, C, D and F together."""
import pytest

from lifeline import campaign as CP
from lifeline.modules import b_routes as B


@pytest.fixture(scope="module")
def C5(P):
    """Five campaign cases from the selection: tier S, tier M, tier L (landslide), trap 47, trap 48."""
    S_, M_, L_, l2, t47, t48 = P["campaign"]
    return {"S": S_, "M": M_, "L": L_, "t47": t47, "t48": t48}


@pytest.fixture(scope="module")
def runs(ds, C5):
    return {cid: CP.run_campaign(ds.case(cid)) for cid in C5.values()}


def test_every_constraint_check_passes(runs):
    for cid, days in runs.items():
        assert len(days) == 7
        for d in days:
            assert all(d["checks"].values()), (cid, d["day"], [k for k, v in d["checks"].items() if not v])


def test_calendar_closures(ds, runs, C5):
    c = ds.case(C5["L"])
    days = runs[C5["L"]]
    assert days[0]["closed"] == []
    assert days[1]["closed"] == sorted(c.wave_roads(0))
    assert days[4]["closed"] == sorted(set(c.wave_roads(3)))
    assert days[5]["closed"] == days[6]["closed"] == sorted(set(c.all_wave_roads()))
    assert [d["dest"] for d in days] == [c.targets[i] for i in (0, 1, 2, 0, 1, 2, 0)]


def test_unreachable_day_skips_trip_and_load(runs):
    seen = False
    for days in runs.values():
        for d in days:
            if not d["trip"]:
                seen = True
                assert d["route"] is None and d["load"] is None
    assert seen  # the landslide/trap cases do cut targets off


def test_day7_never_loads(runs):
    for days in runs.values():
        assert days[6]["load"] is None


def test_storm_minutes_rounded_up(ds, C5):
    c = ds.case(C5["M"])
    w = CP.day_world(c, 2)
    for r0, r2 in zip(c.roads, w["roads"]):
        assert r2.minutes == -(-3 * r0.minutes // 2)


def test_value_multipliers(ds, C5):
    c = ds.case(C5["S"])
    for day, cat, mult in ((2, 3, 2), (3, 0, 2), (5, 2, 3)):
        w = CP.day_world(c, day)
        for cr, v in zip(c.crates, w["values"]):
            assert v == (cr.value * mult if cr.cat == cat else cr.value)


def test_dangerous_area_penalties(ds, C5):
    c = ds.case(C5["S"])
    w = CP.day_world(c, 4)
    assert w["penalty"] == [p * 2 if p >= 2 else p for p in c.penalty]


def test_dp_never_worse_than_greedy_and_trap47_detected(runs, C5):
    for days in runs.values():
        for d in days:
            if d["load"] is not None:
                assert d["load"].value >= d["load_baseline"].value
            if d["trip"]:
                assert d["route_cost"] <= d["bfs_cost"]
    d1 = runs[C5["t47"]][0]
    assert d1["load_baseline"].value <= 0.6 * d1["load"].value


def test_trap48_route_detected(ds, runs, C5):
    d1 = runs[C5["t48"]][0]
    assert d1["trip"] and d1["bfs_cost"] >= 1.5 * d1["route_cost"]


def test_render_contains_every_day(ds, runs, C5):
    txt = CP.render(ds.case(C5["S"]), runs[C5["S"]])
    for k in range(1, 8):
        assert "Day %d" % k in txt
    assert "SUMMARY" in txt
