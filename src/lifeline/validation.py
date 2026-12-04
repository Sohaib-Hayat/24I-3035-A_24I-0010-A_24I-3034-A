"""Validation layer: every decision module checks its input here first.

Malformed input raises InvalidInput with a readable message. Infeasible but
well-formed situations (no route, nothing fits, empty queue, unsatisfiable
rules) are NOT errors: the modules return an explicit "none" result.
"""

ALPHABET = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-")


class InvalidInput(ValueError):
    pass


def _int(x, name):
    if isinstance(x, bool) or not isinstance(x, int):
        raise InvalidInput("%s must be an integer, got %r" % (name, x))
    return x


def check_crates(weights, values, capacity):
    if len(weights) != len(values):
        raise InvalidInput("weights and values differ in length")
    _int(capacity, "capacity")
    if capacity < 0:
        raise InvalidInput("capacity %d is negative" % capacity)
    for i, (w, v) in enumerate(zip(weights, values)):
        _int(w, "weight[%d]" % i)
        _int(v, "value[%d]" % i)
        if w <= 0:
            raise InvalidInput("crate %d has non-positive weight %d" % (i, w))
        if v < 0:
            raise InvalidInput("crate %d has negative value %d" % (i, v))


def check_network(V, roads, penalty):
    _int(V, "V")
    if V <= 0:
        raise InvalidInput("network has no locations")
    if len(penalty) != V:
        raise InvalidInput("penalty list has %d entries for %d locations" % (len(penalty), V))
    for i, p in enumerate(penalty):
        _int(p, "penalty[%d]" % i)
        if p < 0:
            raise InvalidInput("location %d has negative penalty" % i)
    seen = set()
    for r in roads:
        no, u, v, minutes, cable = r
        for name, x in (("road_no", no), ("u", u), ("v", v), ("minutes", minutes), ("cable", cable)):
            _int(x, "road %r %s" % (no, name))
        if not (0 <= u < V and 0 <= v < V) or u == v:
            raise InvalidInput("road %d has invalid endpoints %d-%d" % (no, u, v))
        if minutes <= 0:
            raise InvalidInput("road %d has non-positive minutes %d" % (no, minutes))
        if no in seen:
            raise InvalidInput("road number %d repeated" % no)
        seen.add(no)


def check_source(V, src):
    _int(src, "source")
    if not 0 <= src < V:
        raise InvalidInput("source %d is not a location" % src)


def check_windows(windows):
    ids = set()
    for w in windows:
        wid, s, f, val = w
        for name, x in (("id", wid), ("start", s), ("finish", f), ("value", val)):
            _int(x, "window %r %s" % (wid, name))
        if s >= f:
            raise InvalidInput("window %d has start %d >= finish %d" % (wid, s, f))
        if val < 0:
            raise InvalidInput("window %d has negative value" % wid)
        if wid in ids:
            raise InvalidInput("window id %d repeated" % wid)
        ids.add(wid)


def check_alarms(alarms):
    last = None
    ids = set()
    for a in alarms:
        aid, tick, pr = a
        for name, x in (("id", aid), ("tick", tick), ("priority", pr)):
            _int(x, "alarm %r %s" % (aid, name))
        if tick < 0:
            raise InvalidInput("alarm %d has negative tick" % aid)
        if last is not None and tick < last:
            raise InvalidInput("alarm %d arrives at tick %d before tick %d" % (aid, tick, last))
        if not 1 <= pr <= 10:
            raise InvalidInput("alarm %d priority %d outside 1..10" % (aid, pr))
        if aid in ids:
            raise InvalidInput("alarm id %d repeated" % aid)
        ids.add(aid)
        last = tick


def check_text(s, name="text", alphabet=ALPHABET, allow_empty=True):
    if not isinstance(s, str):
        raise InvalidInput("%s must be a string" % name)
    if not allow_empty and not s:
        raise InvalidInput("%s is empty" % name)
    bad = set(s) - alphabet
    if bad:
        raise InvalidInput("%s contains symbols outside the alphabet: %s" % (name, "".join(sorted(bad))[:10]))


def check_dims(dims):
    if len(dims) < 2:
        raise InvalidInput("a chain needs at least two dimensions (one matrix)")
    for i, d in enumerate(dims):
        _int(d, "dim[%d]" % i)
        if d <= 0:
            raise InvalidInput("dim %d is not positive" % i)


def check_prices(prices):
    for j, p in enumerate(prices, 1):
        _int(p, "price[%d]" % j)
        if p < 0:
            raise InvalidInput("price of length %d is negative" % j)


def check_cnf(nvars, clauses):
    _int(nvars, "number of switches")
    if nvars < 0:
        raise InvalidInput("negative number of switches")
    for i, c in enumerate(clauses):
        if len(c) == 0:
            raise InvalidInput("rule %d is empty" % i)
        for lit in c:
            _int(lit, "rule %d literal" % i)
            if lit == 0 or abs(lit) > nvars:
                raise InvalidInput("rule %d uses literal %d outside 1..%d" % (i, lit, nvars))


def check_items(values, target):
    _int(target, "target")
    for i, v in enumerate(values):
        _int(v, "item %d" % i)
        if v <= 0:
            raise InvalidInput("item %d value %d is not positive" % (i, v))
    if target < 0:
        raise InvalidInput("target is negative")


def check_points(points):
    for i, p in enumerate(points):
        if len(p) != 2:
            raise InvalidInput("site %d is not a point" % i)
        _int(p[0], "x[%d]" % i)
        _int(p[1], "y[%d]" % i)


def check_graph(n, edges):
    _int(n, "number of nodes")
    for (u, v) in edges:
        _int(u, "edge end")
        _int(v, "edge end")
        if not (0 <= u < n and 0 <= v < n) or u == v:
            raise InvalidInput("edge %d-%d is invalid for %d nodes" % (u, v, n))


def check_digits(s, name):
    if not isinstance(s, str) or not s or not s.isdigit() or not s.isascii():
        raise InvalidInput("%s must be a non-empty decimal string" % name)
