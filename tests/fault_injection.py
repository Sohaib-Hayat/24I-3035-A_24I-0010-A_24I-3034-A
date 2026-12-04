#!/usr/bin/env python3
"""Runs the test suite once clean and once per injected fault.

Expected: the clean run passes; every faulty run FAILS (the suite detects the
fault). Writes results/fault_injection_report.txt.

    python tests/fault_injection.py
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import faults  # noqa: E402


def run(fault=None):
    env = dict(os.environ)
    env.pop("LIFELINE_FAULT", None)
    if fault:
        env["LIFELINE_FAULT"] = fault
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-rf", HERE],
                       cwd=ROOT, env=env, capture_output=True, text=True)
    out = p.stdout
    failed = re.findall(r"^FAILED (\S+)", out, re.M)
    summary = [l for l in out.splitlines() if re.search(r"\d+ (passed|failed)", l)]
    return p.returncode, failed, summary[-1] if summary else out[-300:]


def main():
    lines = ["FAULT-INJECTION REPORT", "=" * 60]
    rc, failed, summ = run()
    lines.append("clean run: exit %d, %s" % (rc, summ))
    ok = rc == 0
    for name, fn in faults.FAULTS.items():
        rc, failed, summ = run(name)
        detected = rc != 0 and failed
        ok = ok and bool(detected)
        lines.append("")
        lines.append("fault %-24s %s" % (name, "DETECTED" if detected else "NOT DETECTED"))
        lines.append("  what: %s" % fn.__doc__.strip())
        lines.append("  suite: %s" % summ)
        for f in failed[:8]:
            lines.append("    failed: %s" % f)
        if len(failed) > 8:
            lines.append("    ... and %d more" % (len(failed) - 8))
    lines.append("")
    lines.append("RESULT: %s" % ("every fault detected" if ok else "SOME FAULT NOT DETECTED or clean run failed"))
    txt = "\n".join(lines)
    print(txt)
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    with open(os.path.join(ROOT, "results", "fault_injection_report.txt"), "w") as f:
        f.write(txt + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
