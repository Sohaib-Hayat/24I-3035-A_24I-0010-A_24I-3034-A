"""Data loader for LIFELINE.

Reads either
  * the master dataset (the only data used in Iteration 2): a folder with one
    CSV file per sheet. Release master_release_v1 has the columns of cases.xlsx
    plus two trailing columns, group_no and orig_case_id, in every table; a
    folder without them (our own test fixtures) is read too; or
  * the group workbook cases.xlsx (20 sheets, Iteration 1 format).

The master dataset has 3,622 cases and about 13 million rows, more than fits
comfortably in memory as Python objects. The CSV loader therefore reads only
the cases table eagerly and, for every other table, builds an index
case_id -> (first byte, end byte): every table stores the rows of one case
contiguously and in master order (checked while indexing). A case is parsed
from its byte ranges the first time it is asked for, and the most recently
used cases are kept in a small cache.

Library use: openpyxl / csv are used only to read files. No decision
algorithm is performed here.
"""
import csv
import hashlib
import io
import os
import re
from collections import OrderedDict, namedtuple

SHEETS = OrderedDict([
    ("cases", ["case_id", "group_seed", "case_no", "tier", "scenario", "capacity", "target_0", "target_1",
               "target_2", "edit_bound", "tour_length", "sensor_nodes", "sensor_k", "safety_vars", "rations_target"]),
    ("crates", ["case_id", "crate_id", "cat", "weight", "value", "expiry", "serial"]),
    ("locations", ["case_id", "loc_id", "type", "penalty"]),
    ("roads", ["case_id", "road_no", "u", "v", "minutes", "cable"]),
    ("waves", ["case_id", "wave_no", "road_no"]),
    ("radio_log", ["case_id", "part", "text"]),
    ("radio_patterns", ["case_id", "pattern_no", "pattern", "count"]),
    ("radio_reports", ["case_id", "report_a", "report_b"]),
    ("windows", ["case_id", "window_id", "start", "finish", "value"]),
    ("incidents", ["case_id", "alarm_id", "tick", "priority"]),
    ("sites", ["case_id", "site_no", "x", "y"]),
    ("tour", ["case_id", "step", "site_no"]),
    ("pipeline_dims", ["case_id", "idx", "dim"]),
    ("drum_prices", ["case_id", "length", "price"]),
    ("sensor_edges", ["case_id", "u", "v"]),
    ("sensor_cover", ["case_id", "node"]),
    ("safety_rules", ["case_id", "rule_no", "lit_1", "lit_2", "lit_3"]),
    ("safety_planted", ["case_id", "switch", "value"]),
    ("rations", ["case_id", "item", "value", "planted"]),
    ("claims", ["case_id", "cargo_opt", "window_count_opt", "window_value_opt", "drum_opt", "tour_opt", "cover_min"]),
])

MASTER_EXTRA = ["group_no", "orig_case_id"]   # trailing columns of master_release_v1

TEXT_COLUMNS = {("cases", "case_id"), ("cases", "tier"), ("locations", "type"), ("radio_log", "text"),
                ("radio_patterns", "pattern"), ("radio_reports", "report_a"), ("radio_reports", "report_b")}

Crate = namedtuple("Crate", "id cat weight value expiry serial")
Road = namedtuple("Road", "no u v minutes cable")
Window = namedtuple("Window", "id start finish value")
Alarm = namedtuple("Alarm", "id tick priority")


class DataError(Exception):
    """Raised when a data file cannot be read in the expected format."""


class Case:
    """One disaster sector, assembled from all sheets by case_id."""

    def __init__(self, case_id, rows, meta=None):
        c = rows["cases"][0]
        self.case_id = case_id
        meta = meta or {}
        self.group_no = meta.get("group_no")
        self.orig_case_id = meta.get("orig_case_id", case_id)
        (_, self.group_seed, self.case_no, self.tier, self.scenario, self.capacity, t0, t1, t2,
         self.edit_bound, self.tour_length, self.sensor_nodes, self.sensor_k, self.safety_vars,
         self.rations_target) = c
        self.targets = [t0, t1, t2]
        self.crates = [Crate(r[1], r[2], r[3], r[4], r[5], r[6]) for r in rows["crates"]]
        locs = sorted(rows["locations"], key=lambda r: r[1])
        self.V = len(locs)
        self.loc_type = [r[2] for r in locs]
        self.penalty = [r[3] for r in locs]
        self.roads = [Road(r[1], r[2], r[3], r[4], r[5]) for r in sorted(rows["roads"], key=lambda r: r[1])]
        waves = OrderedDict()
        for r in sorted(rows["waves"], key=lambda r: (r[1], r[2])):
            waves.setdefault(r[1], []).append(r[2])
        self.waves = waves  # wave_no -> list of road_no (wave_no as stored, 1..k)
        self.log = "".join(r[2] for r in sorted(rows["radio_log"], key=lambda r: r[1]))
        self.patterns = [(r[1], r[2], r[3]) for r in sorted(rows["radio_patterns"], key=lambda r: r[1])]
        # Most groups store one report pair; a few store several. Module E compares
        # the first pair (the one edit_bound is stated for); all pairs are kept.
        self.report_pairs = [(r[1], r[2]) for r in rows["radio_reports"]]
        rep = rows["radio_reports"][0] if rows["radio_reports"] else (case_id, "", "")
        self.report_a, self.report_b = rep[1], rep[2]
        self.windows = [Window(r[1], r[2], r[3], r[4]) for r in rows["windows"]]
        self.alarms = [Alarm(r[1], r[2], r[3]) for r in rows["incidents"]]
        self.sites = [(r[2], r[3]) for r in sorted(rows["sites"], key=lambda r: r[1])]
        self.tour = [r[2] for r in sorted(rows["tour"], key=lambda r: r[1])]
        self.dims = [r[2] for r in sorted(rows["pipeline_dims"], key=lambda r: r[1])]
        self.drum_prices = [r[2] for r in sorted(rows["drum_prices"], key=lambda r: r[1])]  # index j-1 = length j
        self.sensor_edges = [(r[1], r[2]) for r in rows["sensor_edges"]]
        self.sensor_cover = [r[1] for r in rows["sensor_cover"]]
        self.safety_rules = [(r[2], r[3], r[4]) for r in sorted(rows["safety_rules"], key=lambda r: r[1])]
        self.safety_planted = {r[1]: r[2] for r in rows["safety_planted"]}
        rat = sorted(rows["rations"], key=lambda r: r[1])
        self.rations = [r[2] for r in rat]
        self.rations_planted = [r[3] for r in rat]
        cl = rows["claims"][0] if rows["claims"] else None
        self.claims = None if cl is None else dict(zip(SHEETS["claims"][1:], cl[1:]))

    def wave_roads(self, i):
        """Roads of campaign wave i, meaning wave (i mod number of waves).

        Waves are stored with wave_no 1..k; campaign wave i maps to the
        (i mod k)-th wave in ascending wave_no order (wave 0 = first wave)."""
        keys = list(self.waves.keys())
        if not keys:
            return []
        return list(self.waves[keys[i % len(keys)]])

    def all_wave_roads(self):
        out = []
        for k in self.waves:
            out.extend(self.waves[k])
        return out

    def __repr__(self):
        return "Case(%s, tier %s, scenario %s)" % (self.case_id, self.tier, self.scenario)


class Dataset:
    """Cases held in memory, grouped by case_id (cases.xlsx, small CSV folders)."""

    CACHE_CASES = 96

    def __init__(self, sheets, source, checksum, version=None, meta=None):
        self.source = source
        self.checksum = checksum
        self.version = version
        self._meta = meta or {}
        grouped = {name: {} for name in SHEETS}
        for name, rows in sheets.items():
            for r in rows:
                grouped[name].setdefault(r[0], []).append(r)
        # master order = order of rows in the cases sheet
        self.order = [r[0] for r in sheets["cases"]]
        self._case_rows = {cid: grouped["cases"][cid][0] for cid in self.order}
        self._grouped = grouped
        self._cache = OrderedDict()

    # -- row access (overridden by the lazy master loader)
    def rows(self, name, cid):
        return self._grouped[name].get(cid, [])

    def case_ids(self, tier=None):
        if tier is None:
            return list(self.order)
        return [cid for cid in self.order if self._case_rows[cid][3] == tier]

    def case_row(self, cid):
        return self._case_rows[cid]

    def __len__(self):
        return len(self.order)

    def case(self, cid):
        c = self._cache.get(cid)
        if c is not None:
            self._cache.move_to_end(cid)
            return c
        if cid not in self._case_rows:
            raise KeyError("unknown case_id %s" % cid)
        rows = {name: (self.rows(name, cid) if name != "cases" else [self._case_rows[cid]]) for name in SHEETS}
        c = Case(cid, rows, self._meta.get(cid))
        self._cache[cid] = c
        if len(self._cache) > self.CACHE_CASES:
            self._cache.popitem(last=False)
        return c

    def cases(self, tier=None, ids=None):
        """Cases of a tier (or the given ids) in master order, parsed one at a time."""
        for cid in (ids if ids is not None else self.case_ids(tier)):
            yield self.case(cid)

    def __getstate__(self):
        st = dict(self.__dict__)
        st["_cache"] = OrderedDict()
        return st


class MasterDataset(Dataset):
    """Lazy reader of the master CSV folder: cases table in memory, other tables by byte range."""

    def __init__(self, path, case_rows, meta, index, extra_cols, checksum, version):
        self.source = path
        self.checksum = checksum
        self.version = version
        self._meta = meta
        self.order = [r[0] for r in case_rows]
        self._case_rows = {r[0]: r for r in case_rows}
        self._index = index            # name -> {case_id: (start, end)}
        self._extra = extra_cols       # name -> number of trailing master columns
        self._cache = OrderedDict()

    def rows(self, name, cid):
        span = self._index[name].get(cid)
        if span is None:
            return []
        cols = SHEETS[name]
        with open(os.path.join(self.source, name + ".csv"), "rb") as f:
            f.seek(span[0])
            text = f.read(span[1] - span[0]).decode("utf-8")
        out = []
        for r in csv.reader(io.StringIO(text, newline="")):
            if not r:
                continue
            if len(r) != len(cols) + self._extra[name]:
                raise DataError("%s.csv: row of %s has %d fields" % (name, cid, len(r)))
            out.append(tuple(_coerce(name, c, x) for c, x in zip(cols, r)))
        return out


def _sha256_files(paths):
    h = hashlib.sha256()
    for p in sorted(paths):
        with open(p, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
    return h.hexdigest()


def _coerce(sheet, col, v):
    if col == "case_id" or (sheet, col) in TEXT_COLUMNS:
        return "" if v is None else str(v)
    if isinstance(v, bool):
        raise DataError("%s.%s holds a boolean" % (sheet, col))
    if isinstance(v, int):
        return v
    if isinstance(v, float) and v.is_integer():
        return int(v)
    if isinstance(v, str):
        s = v.strip()
        try:
            return int(s)
        except ValueError:
            raise DataError("%s.%s holds non-integer %r" % (sheet, col, v))
    raise DataError("%s.%s holds %r" % (sheet, col, v))


def load_xlsx(path):
    from openpyxl import load_workbook
    wb = load_workbook(path, read_only=True, data_only=False)
    names = wb.sheetnames
    if names != list(SHEETS):
        raise DataError("sheets %s do not match the expected 20 sheets" % names)
    out = {}
    for name, cols in SHEETS.items():
        it = wb[name].iter_rows(values_only=True)
        hdr = list(next(it))
        if hdr[:len(cols)] != cols:
            raise DataError("sheet %s header %s != %s" % (name, hdr, cols))
        rows = []
        for r in it:
            if r is None or all(x is None for x in r):
                continue
            rows.append(tuple(_coerce(name, c, x) for c, x in zip(cols, r)))
        out[name] = rows
    wb.close()
    return Dataset(out, path, _sha256_files([path]))


def _csv_files(path):
    return [os.path.join(path, n + ".csv") for n in SHEETS]


def _read_version(path):
    """VERSION file if present, else the release name cited in the master README."""
    for cand in ("VERSION", "version.txt", "VERSION.txt"):
        vp = os.path.join(path, cand)
        if os.path.exists(vp):
            with open(vp, encoding="utf-8") as f:
                return f.read().strip()
    rp = os.path.join(path, "README.md")
    if os.path.exists(rp):
        with open(rp, encoding="utf-8") as f:
            txt = f.read()
        m = re.search(r"Cite it in your submission as \*\*([^*]+)\*\*", txt)
        if m:
            return m.group(1).strip()
        m = re.search(r"release (v\d+)", txt)
        if m:
            return "master_release_" + m.group(1)
    return None


def _header(name, hdr):
    """Number of trailing master columns, or DataError if the header is wrong."""
    cols = SHEETS[name]
    if hdr == cols:
        return 0
    if hdr == cols + MASTER_EXTRA:
        return len(MASTER_EXTRA)
    raise DataError("file %s.csv header %s != %s" % (name, hdr, cols))


def _index_table(fp, name, order_pos):
    """case_id -> (start byte, end byte) of its contiguous block of rows."""
    index = {}
    with open(fp, "rb") as f:
        hdr = next(csv.reader([f.readline().decode("utf-8-sig").rstrip("\r\n")]))
        extra = _header(name, hdr)
        pos = f.tell()
        cur, start, last_rank = None, pos, -1
        for line in f:
            cid = line.split(b",", 1)[0].decode("utf-8").strip()
            if cid == "":
                pos += len(line)
                continue
            if cid != cur:
                if cur is not None:
                    index[cur] = (start, pos)
                if cid in index:
                    raise DataError("%s.csv: rows of case %s are not contiguous" % (name, cid))
                rank = order_pos.get(cid)
                if rank is None:
                    raise DataError("%s.csv: case_id %s is not in cases.csv" % (name, cid))
                if rank < last_rank:
                    raise DataError("%s.csv: case %s is out of master order" % (name, cid))
                cur, start, last_rank = cid, pos, rank
            pos += len(line)
        if cur is not None:
            index[cur] = (start, pos)
    return index, extra


def load_csv_dir(path, checksum=None):
    for fp in _csv_files(path):
        if not os.path.exists(fp):
            raise DataError("missing %s" % fp)
    if checksum is None:
        checksum = _sha256_files(_csv_files(path))
    case_rows, meta = [], {}
    with open(os.path.join(path, "cases.csv"), newline="", encoding="utf-8-sig") as f:
        rd = csv.reader(f)
        hdr = next(rd)
        extra = _header("cases", hdr)
        cols = SHEETS["cases"]
        for r in rd:
            if not r:
                continue
            if len(r) != len(cols) + extra:
                raise DataError("cases.csv row %s has %d fields" % (r[:1], len(r)))
            row = tuple(_coerce("cases", c, x) for c, x in zip(cols, r))
            if row[0] in meta:
                raise DataError("case_id %s repeated in cases.csv" % row[0])
            case_rows.append(row)
            meta[row[0]] = {"group_no": r[len(cols)], "orig_case_id": r[len(cols) + 1]} if extra else {}
    order_pos = {r[0]: i for i, r in enumerate(case_rows)}
    index, extras = {}, {"cases": extra}
    for name in SHEETS:
        if name == "cases":
            continue
        index[name], extras[name] = _index_table(os.path.join(path, name + ".csv"), name, order_pos)
    return MasterDataset(path, case_rows, meta, index, extras, checksum, _read_version(path))


def _load_uncached(path, checksum=None):
    if os.path.isdir(path):
        return load_csv_dir(path, checksum)
    if path.lower().endswith(".xlsx"):
        return load_xlsx(path)
    raise DataError("unknown data source %s (expected .xlsx or a CSV folder)" % path)


def verify_checksums(path):
    """Check every file listed in the release's CHECKSUMS.txt.

    Returns [(file name, matches)] or None when the source has no CHECKSUMS.txt."""
    cp = os.path.join(str(path), "CHECKSUMS.txt") if os.path.isdir(str(path)) else None
    if cp is None or not os.path.exists(cp):
        return None
    out = []
    with open(cp, encoding="utf-8") as f:
        for line in f:
            parts = line.split()
            if len(parts) != 2:
                continue
            want, name = parts[0].lower(), parts[1].lstrip("*")
            fp = os.path.join(str(path), name)
            out.append((name, os.path.exists(fp) and _sha256_files([fp]) == want))
    return out


def default_data_path(root):
    """The master dataset folder if present (Iteration 2 data), else the group workbook."""
    for cand in (os.path.join(root, "data", "master_v1"), os.path.join(root, "data", "master")):
        if os.path.isdir(cand):
            return cand
    return os.path.join(root, "data", "cases.xlsx")


def load(path, cache_dir=None):
    """Load a master-dataset CSV folder or cases.xlsx.

    With cache_dir, the parsed workbook (or the byte index of the CSV folder)
    is pickled under the SHA-256 of the source files, so a changed file is
    always re-read."""
    if not os.path.exists(path):
        raise DataError("data source %s does not exist" % path)
    if cache_dir is None:
        return _load_uncached(path)
    import pickle
    if os.path.isdir(path):
        files = [f for f in _csv_files(path) if os.path.exists(f)]
    else:
        files = [path]
    key = _sha256_files(files)
    os.makedirs(cache_dir, exist_ok=True)
    cp = os.path.join(cache_dir, "dataset_%s.pkl" % key[:16])
    if os.path.exists(cp):
        with open(cp, "rb") as f:
            ds = pickle.load(f)
        ds.source = path
        ds._cache = OrderedDict()
        return ds
    ds = _load_uncached(path, key)
    with open(cp, "wb") as f:
        pickle.dump(ds, f, protocol=pickle.HIGHEST_PROTOCOL)
    return ds
