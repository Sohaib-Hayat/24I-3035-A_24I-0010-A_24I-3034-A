"""Module E - Radio logs.

1. Phrase search: every start position (0-based) of pattern P in log T, overlaps included.
   primary  : kmp_search   - prefix (failure) function, O(n + m)
   baseline : naive_search - compare at every shift, O(nm) worst case
2. Report comparison: minimum insertions/deletions/replacements a -> b, with an edit script.
   primary  : edit_distance - DP table O(|a||b|) time and space, traceback
3. Compact transmission: prefix-free binary code of minimum total length for T.
   primary  : huffman      - own binary heap, O(n + k log k), k = distinct symbols
   baseline : fixed_code   - 6 bits per symbol (38-symbol alphabet)

Operation counts (String matching): character comparisons, table entries built
(failure function entries, DP cells), heap operations for Huffman.
"""
from ..core.heap import BinaryHeap
from ..core.util import NO_DEADLINE
from ..validation import check_text, InvalidInput

ALPHABET_ORDER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-"


# ---------------------------------------------------------------- search

def prefix_function(p, stats=None):
    m = len(p)
    pi = [0] * m
    k = 0
    comps = 0
    for i in range(1, m):
        while k > 0 and p[i] != p[k]:  # each failed comparison falls back one border
            comps += 1
            k = pi[k - 1]
        comps += 1
        if p[i] == p[k]:
            k += 1
        pi[i] = k
    if stats is not None:
        stats["table_entries"] = stats.get("table_entries", 0) + m
        stats["pre_comparisons"] = stats.get("pre_comparisons", 0) + comps
    return pi


def kmp_search(text, pat, stats=None, deadline=NO_DEADLINE):
    check_text(text, "log")
    check_text(pat, "pattern", allow_empty=False)
    m = len(pat)
    pi = prefix_function(pat, stats)
    out = []
    k = 0
    comps = 0
    for i, ch in enumerate(text):
        while True:
            comps += 1
            if ch == pat[k]:
                k += 1
                break
            if k == 0:
                break
            k = pi[k - 1]
        if k == m:
            out.append(i - m + 1)
            k = pi[k - 1]
        if (i & 0xFFFF) == 0:
            deadline.check()
    if stats is not None:
        stats["char_comparisons"] = stats.get("char_comparisons", 0) + comps
    return out


def naive_search(text, pat, stats=None, deadline=NO_DEADLINE):
    check_text(text, "log")
    check_text(pat, "pattern", allow_empty=False)
    n, m = len(text), len(pat)
    out = []
    comps = 0
    for s in range(n - m + 1):
        j = 0
        while j < m:
            comps += 1
            if text[s + j] != pat[j]:
                break
            j += 1
        if j == m:
            out.append(s)
        if (s & 0xFFFF) == 0:
            deadline.check()
    if stats is not None:
        stats["char_comparisons"] = stats.get("char_comparisons", 0) + comps
    return out


# ---------------------------------------------------------------- edit distance

def edit_distance(a, b, stats=None, deadline=NO_DEADLINE):
    """Returns (distance, script). Script entries:
    ('M', i, j) keep a[i]=b[j]; ('R', i, j) replace a[i] by b[j];
    ('D', i, -1) delete a[i]; ('I', i, j) insert b[j] before a[i] (i may equal len(a)).
    Tie order in traceback: match/replace, then delete, then insert."""
    check_text(a, "report_a")
    check_text(b, "report_b")
    n, m = len(a), len(b)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        D[i][0] = i
    for j in range(m + 1):
        D[0][j] = j
    for i in range(1, n + 1):
        ai = a[i - 1]
        prev = D[i - 1]
        cur = D[i]
        for j in range(1, m + 1):
            sub = prev[j - 1] + (0 if ai == b[j - 1] else 1)
            dele = prev[j] + 1
            ins = cur[j - 1] + 1
            best = sub
            if dele < best:
                best = dele
            if ins < best:
                best = ins
            cur[j] = best
        if (i & 255) == 0:
            deadline.check()
    script = []
    i, j = n, m
    while i > 0 or j > 0:
        if i > 0 and j > 0 and D[i][j] == D[i - 1][j - 1] + (0 if a[i - 1] == b[j - 1] else 1):
            script.append(("M" if a[i - 1] == b[j - 1] else "R", i - 1, j - 1))
            i -= 1
            j -= 1
        elif i > 0 and D[i][j] == D[i - 1][j] + 1:
            script.append(("D", i - 1, -1))
            i -= 1
        else:
            script.append(("I", i, j - 1))
            j -= 1
    script.reverse()
    if stats is not None:
        stats["cells"] = stats.get("cells", 0) + n * m
        stats["char_comparisons"] = stats.get("char_comparisons", 0) + n * m
    return D[n][m], script


def apply_script(a, b, script):
    """Replays an edit script on a; used by tests to check the contract."""
    out = []
    for op, i, j in script:
        if op in ("M", "R", "I"):
            out.append(b[j])
    return "".join(out)


def script_cost(script):
    return sum(1 for s in script if s[0] != "M")


# ---------------------------------------------------------------- Huffman

def frequencies(text):
    f = {}
    for ch in text:
        f[ch] = f.get(ch, 0) + 1
    return f


def huffman(text, stats=None):
    """Returns (code dict symbol->bitstring, total bits).
    Ties in the heap: (weight, creation order); leaves are created in alphabet
    order, internal nodes after them, so the code is deterministic."""
    check_text(text, "log")
    freq = frequencies(text)
    if not freq:
        return {}, 0
    symbols = [c for c in ALPHABET_ORDER if c in freq]
    if len(symbols) == 1:  # a single symbol still needs one bit per symbol
        return {symbols[0]: "0"}, freq[symbols[0]]
    h = BinaryHeap()
    # node: (weight, order, symbol or None, left, right)
    nodes = []
    for c in symbols:
        nodes.append((c, None, None))
        h.push((freq[c], len(nodes) - 1))
    while len(h) > 1:
        w1, i1 = h.pop()
        w2, i2 = h.pop()
        nodes.append((None, i1, i2))
        h.push((w1 + w2, len(nodes) - 1))
    _, root = h.pop()
    code = {}
    stack = [(root, "")]
    while stack:
        idx, pre = stack.pop()
        sym, l, r = nodes[idx]
        if sym is not None:
            code[sym] = pre
        else:
            stack.append((l, pre + "0"))
            stack.append((r, pre + "1"))
    total = sum(freq[c] * len(code[c]) for c in freq)
    if stats is not None:
        stats.update(h.stats())
        stats["symbols_counted"] = len(text)
        stats["distinct"] = len(symbols)
    return code, total


def fixed_code(text, bits=6):
    check_text(text, "log")
    syms = sorted(set(text), key=ALPHABET_ORDER.index)
    if len(syms) > (1 << bits):
        raise InvalidInput("too many symbols for a %d-bit code" % bits)
    code = {c: format(ALPHABET_ORDER.index(c), "0%db" % bits) for c in syms}
    return code, bits * len(text)


def is_prefix_free(code):
    words = sorted(code.values())
    return all(not words[i + 1].startswith(words[i]) for i in range(len(words) - 1))


def encode(text, code):
    return "".join(code[c] for c in text)


def decode(bits, code):
    inv = {v: k for k, v in code.items()}
    out = []
    cur = ""
    for b in bits:
        cur += b
        if cur in inv:
            out.append(inv[cur])
            cur = ""
    if cur:
        raise ValueError("trailing bits")
    return "".join(out)
