import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)

from lifeline.loader import default_data_path  # noqa: E402

# Iteration 2 tests run on the master dataset (data/master_v1, master_release_v1).
DATA = os.environ.get("LIFELINE_DATA", default_data_path(ROOT))


def pytest_configure(config):
    # Fault injection: tests/fault_injection.py sets LIFELINE_FAULT to break one
    # rule on purpose; the suite must then fail.
    fault = os.environ.get("LIFELINE_FAULT")
    if fault:
        import faults
        faults.apply(fault)


@pytest.fixture(scope="session")
def master():
    """The whole master dataset (3,622 cases)."""
    from lifeline.loader import load
    return load(DATA, cache_dir=os.path.join(ROOT, ".cache"))


@pytest.fixture(scope="session")
def ds(master):
    """The master dataset seen through our group's test set: ds.cases() iterates the
    seed-35 samples (20 S + 20 M + 6 L + 8 X cases), ds.case() reaches any case."""
    from lifeline import selection
    return selection.SampleView(master, selection.sample_ids(master))


@pytest.fixture(scope="session")
def P(master):
    """Named cases (traps, campaign cases, ...) chosen by lifeline/selection.py."""
    from lifeline import selection
    return selection.picks(master)


@pytest.fixture(scope="session")
def traps(ds):
    """case_no -> every tier-X test-set case of that trap (two of each with s = 35)."""
    out = {46: [], 47: [], 48: [], 49: []}
    for cid in ds.case_ids("X"):
        out[ds.case_row(cid)[2]].append(cid)
    return out
