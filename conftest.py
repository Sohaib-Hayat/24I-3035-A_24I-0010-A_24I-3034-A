import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)

DATA = os.environ.get("LIFELINE_DATA", os.path.join(ROOT, "data", "cases.xlsx"))


def pytest_configure(config):
    # Fault injection: tests/fault_injection.py sets LIFELINE_FAULT to break one
    # rule on purpose; the suite must then fail.
    fault = os.environ.get("LIFELINE_FAULT")
    if fault:
        import faults
        faults.apply(fault)


@pytest.fixture(scope="session")
def ds():
    from lifeline.loader import load
    return load(DATA, cache_dir=os.path.join(ROOT, ".cache"))
