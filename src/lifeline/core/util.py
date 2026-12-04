"""Small shared helpers: exact ratio comparison, deadlines, distances."""
import time


class Timeout(Exception):
    """Raised by Deadline.check() when a run exceeds its time budget (DNF)."""


class Deadline:
    """Cooperative time limit. check() is cheap enough to call in inner loops
    every few thousand steps."""

    def __init__(self, seconds):
        self.seconds = seconds
        self.end = None if seconds is None else time.perf_counter() + seconds

    def check(self):
        if self.end is not None and time.perf_counter() > self.end:
            raise Timeout("exceeded %.0f s" % self.seconds)


NO_DEADLINE = Deadline(None)


def ratio_greater(v1, w1, v2, w2):
    """v1/w1 > v2/w2, exact, by cross-multiplication (weights are positive)."""
    return v1 * w2 > v2 * w1


def manhattan(p, q):
    return abs(p[0] - q[0]) + abs(p[1] - q[1])


def sq_euclid(p, q):
    dx = p[0] - q[0]
    dy = p[1] - q[1]
    return dx * dx + dy * dy
