"""Ordering algorithms implemented from first principles.

merge_sort is the sort used inside every decision module (stable, so a key
tie keeps the input order; callers present items in id order, which gives
the required "tie broken by id ascending" total order).

quicksort_first_pivot is kept only as a labelled baseline for the
dock-order trap (case 46): with the first element as pivot, already sorted
input is its worst case. It uses an explicit stack, so deep partitions do
not hit Python's recursion limit; the maximum stack depth is reported.

Operation counts (Ordering family): key comparisons and element moves.
"""


def merge_sort(items, less, stats=None):
    """Return a new list sorted by the strict comparator less(a, b)."""
    a = list(items)
    n = len(a)
    if n < 2:
        if stats is not None:
            stats["comparisons"] = stats.get("comparisons", 0)
            stats["moves"] = stats.get("moves", 0)
        return a
    buf = [None] * n
    comps = 0
    moves = 0
    width = 1
    src, dst = a, buf
    # bottom-up merge sort: no recursion
    while width < n:
        for lo in range(0, n, 2 * width):
            mid = min(lo + width, n)
            hi = min(lo + 2 * width, n)
            i, j, k = lo, mid, lo
            while i < mid and j < hi:
                comps += 1
                if less(src[j], src[i]):  # take right only if strictly smaller -> stable
                    dst[k] = src[j]
                    j += 1
                else:
                    dst[k] = src[i]
                    i += 1
                k += 1
            while i < mid:
                dst[k] = src[i]
                i += 1
                k += 1
            while j < hi:
                dst[k] = src[j]
                j += 1
                k += 1
            moves += hi - lo
        src, dst = dst, src
        width *= 2
    if stats is not None:
        stats["comparisons"] = stats.get("comparisons", 0) + comps
        stats["moves"] = stats.get("moves", 0) + moves
    return src


def quicksort_first_pivot(items, less, stats=None, deadline=None):
    """Baseline: Lomuto-style quicksort with the FIRST element as pivot."""
    a = list(items)
    comps = 0
    moves = 0
    max_depth = 0
    stack = [(0, len(a) - 1, 1)]
    while stack:
        lo, hi, depth = stack.pop()
        if depth > max_depth:
            max_depth = depth
        if lo >= hi:
            continue
        if deadline is not None:
            deadline.check()
        p = a[lo]
        i = lo
        for j in range(lo + 1, hi + 1):
            comps += 1
            if less(a[j], p):
                i += 1
                if i != j:
                    a[i], a[j] = a[j], a[i]
                    moves += 2
        if i != lo:
            a[lo], a[i] = a[i], a[lo]
            moves += 2
        stack.append((lo, i - 1, depth + 1))
        stack.append((i + 1, hi, depth + 1))
    if stats is not None:
        stats["comparisons"] = stats.get("comparisons", 0) + comps
        stats["moves"] = stats.get("moves", 0) + moves
        stats["max_stack_depth"] = max(stats.get("max_stack_depth", 0), max_depth)
    return a
