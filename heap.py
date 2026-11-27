"""Binary min-heap implemented from first principles.

Items are compared with the < operator, so callers push tuples whose first
fields form the key and whose last field breaks ties (for example an id).
Operation counts (Queues family): key comparisons and element moves. Every
assignment of an element into an array slot counts as one move, so a swap
counts as 2.
"""


class BinaryHeap:
    __slots__ = ("a", "comparisons", "moves", "pushes", "pops")

    def __init__(self):
        self.a = []
        self.comparisons = 0
        self.moves = 0
        self.pushes = 0
        self.pops = 0

    def __len__(self):
        return len(self.a)

    def peek(self):
        if not self.a:
            raise IndexError("peek from empty heap")
        return self.a[0]

    def push(self, item):
        a = self.a
        a.append(item)
        self.pushes += 1
        i = len(a) - 1
        comps = 0
        moves = 1
        # sift up: move the hole upward instead of swapping
        while i > 0:
            p = (i - 1) >> 1
            comps += 1
            if item < a[p]:
                a[i] = a[p]
                moves += 1
                i = p
            else:
                break
        a[i] = item
        moves += 1
        self.comparisons += comps
        self.moves += moves

    def pop(self):
        a = self.a
        if not a:
            raise IndexError("pop from empty heap")
        self.pops += 1
        top = a[0]
        last = a.pop()
        n = len(a)
        if n == 0:
            return top
        comps = 0
        moves = 0
        i = 0
        # sift down the former last element
        while True:
            l = 2 * i + 1
            if l >= n:
                break
            r = l + 1
            c = l
            if r < n:
                comps += 1
                if a[r] < a[l]:
                    c = r
            comps += 1
            if a[c] < last:
                a[i] = a[c]
                moves += 1
                i = c
            else:
                break
        a[i] = last
        moves += 1
        self.comparisons += comps
        self.moves += moves
        return top

    def stats(self):
        return {"comparisons": self.comparisons, "moves": self.moves, "queue_ops": self.pushes + self.pops}
