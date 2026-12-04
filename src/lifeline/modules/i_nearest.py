"""Module I - Nearest sites and checksums.

1. Closest pair: two sites at minimum squared Euclidean distance (exact integers).
   Output (d2, i, j) with i < j; among pairs at the minimum distance the
   lexicographically smallest (i, j) is returned, so every correct method agrees.
   primary  : closest_pair_dc    - divide and conquer, presorted by x and y, O(n log n)
   baseline : closest_pair_brute - all n(n-1)/2 pairs, O(n^2)
2. Long product: product of two long decimal numbers built from crate serials.
   X = serials of odd crate_ids concatenated in id order, Y = serials of even
   crate_ids (our definition; the statement does not fix one - see README).
   primary  : karatsuba  - on little-endian base-10 digit lists, schoolbook below CUTOFF digits
   baseline : schoolbook - O(d^2) digit products

Operation counts: distance evaluations (pair checks); single-digit multiplications
(+ digit additions for Karatsuba's combine step).
"""
from ..core.sorting import merge_sort
from ..core.util import sq_euclid
from ..validation import check_points, check_digits, InvalidInput

CUTOFF = 32


# ================================================================ closest pair

def closest_pair_brute(points, stats=None):
    check_points(points)
    n = len(points)
    if n < 2:
        raise InvalidInput("closest pair needs at least two sites")
    best = None
    checks = 0
    for i in range(n):
        xi, yi = points[i]
        for j in range(i + 1, n):
            dx = xi - points[j][0]
            dy = yi - points[j][1]
            d = dx * dx + dy * dy
            checks += 1
            if best is None or d < best[0]:
                best = (d, i, j)
    if stats is not None:
        stats["distance_checks"] = stats.get("distance_checks", 0) + checks
    return best


def closest_pair_dc(points, stats=None, sort_stats=None):
    check_points(points)
    n = len(points)
    if n < 2:
        raise InvalidInput("closest pair needs at least two sites")
    idx = list(range(n))
    P = points
    px = merge_sort(idx, lambda a, b: (P[a][0], P[a][1], a) < (P[b][0], P[b][1], b), sort_stats)
    py = merge_sort(idx, lambda a, b: (P[a][1], P[a][0], a) < (P[b][1], P[b][0], b), sort_stats)
    checks = [0]

    def better(c, best):
        return best is None or c < best

    def pair(i, j):
        if i > j:
            i, j = j, i
        checks[0] += 1
        return (sq_euclid(P[i], P[j]), i, j)

    def rec(px, py):
        n = len(px)
        if n <= 3:
            best = None
            for a in range(n):
                for b in range(a + 1, n):
                    c = pair(px[a], px[b])
                    if better(c, best):
                        best = c
            return best
        mid = n // 2
        left = set(px[:mid])
        lpy = [i for i in py if i in left]
        rpy = [i for i in py if i not in left]
        bl = rec(px[:mid], lpy)
        br = rec(px[mid:], rpy)
        best = bl if bl < br else br
        xm = P[px[mid]][0]
        d = best[0]
        # inclusive bounds (<= d) so pairs at exactly the best distance are compared,
        # which makes the (i, j) tie rule hold
        strip = [i for i in py if (P[i][0] - xm) ** 2 <= d]
        L = len(strip)
        for a in range(L):
            ya = P[strip[a]][1]
            for b in range(a + 1, L):
                dy = P[strip[b]][1] - ya
                if dy * dy > best[0]:
                    break
                c = pair(strip[a], strip[b])
                if c < best:
                    best = c
        return best

    res = rec(px, py)
    if stats is not None:
        stats["distance_checks"] = stats.get("distance_checks", 0) + checks[0]
    return res


# ================================================================ long multiplication

def serial_numbers(crates):
    odd = "".join(str(c.serial) for c in crates if c.id % 2 == 1)
    even = "".join(str(c.serial) for c in crates if c.id % 2 == 0)
    return odd or "0", even or "0"


def _digits(s):
    return [ord(ch) - 48 for ch in reversed(s)]


def _to_str(d):
    i = len(d) - 1
    while i > 0 and d[i] == 0:
        i -= 1
    return "".join(chr(48 + x) for x in reversed(d[:i + 1]))


def _school(a, b, cnt):
    if not a or not b:
        return [0]
    res = [0] * (len(a) + len(b))
    for i, x in enumerate(a):
        if x == 0:
            cnt[0] += len(b)
            continue
        carry = 0
        k = i
        for y in b:
            t = res[k] + x * y + carry
            res[k] = t % 10
            carry = t // 10
            k += 1
        cnt[0] += len(b)
        while carry:
            t = res[k] + carry
            res[k] = t % 10
            carry = t // 10
            k += 1
    return res


def _add(a, b, cnt):
    n = max(len(a), len(b))
    res = []
    carry = 0
    for i in range(n):
        t = (a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) + carry
        res.append(t % 10)
        carry = t // 10
    if carry:
        res.append(carry)
    cnt[1] += n
    return res


def _sub(a, b, cnt):
    """a - b, assumes a >= b."""
    res = []
    borrow = 0
    for i in range(len(a)):
        t = a[i] - (b[i] if i < len(b) else 0) - borrow
        if t < 0:
            t += 10
            borrow = 1
        else:
            borrow = 0
        res.append(t)
    cnt[1] += len(a)
    while len(res) > 1 and res[-1] == 0:
        res.pop()
    return res


def _shift_add(res, x, k, cnt):
    """res += x * 10^k (in place)."""
    carry = 0
    i = 0
    while i < len(x) or carry:
        if k + i >= len(res):
            res.append(0)
        t = res[k + i] + (x[i] if i < len(x) else 0) + carry
        res[k + i] = t % 10
        carry = t // 10
        i += 1
    cnt[1] += i


def _kara(a, b, cnt):
    n = max(len(a), len(b))
    if min(len(a), len(b)) <= CUTOFF:
        return _school(a, b, cnt)
    h = n // 2
    a0, a1 = a[:h], a[h:] or [0]
    b0, b1 = b[:h], b[h:] or [0]
    z0 = _kara(a0, b0, cnt)
    z2 = _kara(a1, b1, cnt)
    z1 = _kara(_add(a0, a1, cnt), _add(b0, b1, cnt), cnt)
    z1 = _sub(_sub(z1, z0, cnt), z2, cnt)
    res = [0] * (len(a) + len(b) + 1)
    _shift_add(res, z0, 0, cnt)
    _shift_add(res, z1, h, cnt)
    _shift_add(res, z2, 2 * h, cnt)
    return res


def karatsuba(x, y, stats=None):
    check_digits(x, "x")
    check_digits(y, "y")
    cnt = [0, 0]
    r = _to_str(_kara(_digits(x), _digits(y), cnt))
    if stats is not None:
        stats["digit_mults"] = stats.get("digit_mults", 0) + cnt[0]
        stats["digit_adds"] = stats.get("digit_adds", 0) + cnt[1]
    return r


def schoolbook(x, y, stats=None):
    check_digits(x, "x")
    check_digits(y, "y")
    cnt = [0, 0]
    r = _to_str(_school(_digits(x), _digits(y), cnt))
    if stats is not None:
        stats["digit_mults"] = stats.get("digit_mults", 0) + cnt[0]
    return r
