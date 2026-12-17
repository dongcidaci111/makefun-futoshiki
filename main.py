#!/usr/bin/env python3
"""Fast Futoshiki solver: bitmask domains, queue propagation, MRV search.

Each cell keeps a bitmask of its possible values. A work queue holds the
cells whose mask just shrank: a singleton value is removed from its row and
column, and every inequality a < b trims a below b's largest possible value
and b above a's smallest, so bounds travel through still-empty cells (a
chain a < b < c < d caps a at N-3 even before anything is filled). When the
queue drains, hidden singles are assigned (a value that fits in only one
cell of a row or column goes there), which can restart the queue. Search
branches on the open cell with the fewest values left, smallest first,
copying the mask list per guess.

Reads the single file in /input and writes /output/<id>.out; with no input
file it reads stdin and writes stdout (the public sample form).
"""
import os
import sys

# Per-size static tables: peers (same row/column), units (rows + columns).
_TABLES = {}


def tables(n):
    t = _TABLES.get(n)
    if t is None:
        peers = []
        for r in range(n):
            for c in range(n):
                peers.append(
                    [r * n + cc for cc in range(n) if cc != c]
                    + [rr * n + c for rr in range(n) if rr != r]
                )
        units = [[r * n + c for c in range(n)] for r in range(n)]
        units += [[r * n + c for r in range(n)] for c in range(n)]
        t = (peers, units)
        _TABLES[n] = t
    return t


def solve(n, grid, ineq):
    """grid: list of n*n ints (0 = empty); ineq: list of (a, b) cell pairs
    meaning value[a] < value[b]. Returns the solved list of values."""
    peers, units = tables(n)
    full = (1 << n) - 1
    less = [[] for _ in range(n * n)]     # less[a]: cells that must exceed a
    greater = [[] for _ in range(n * n)]  # greater[a]: cells below a
    for a, b in ineq:
        less[a].append(b)
        greater[b].append(a)
    dom0 = [full] * (n * n)
    queue0 = []
    for i, v in enumerate(grid):
        if v:
            dom0[i] = 1 << (v - 1)
            queue0.append(i)
    # Every cell touched by an inequality starts in the queue so the bounds
    # propagate through empty cells before any guessing.
    for a, b in ineq:
        queue0.append(a)
        queue0.append(b)

    def propagate(dom, queue, initial=False):
        inq = bytearray(n * n)
        # Units needing a hidden-single scan; at the root none is scanned yet.
        dirty = bytearray(b"\x01" * (2 * n)) if initial else bytearray(2 * n)
        for a in queue:
            inq[a] = 1
            dirty[a // n] = 1
            dirty[n + a % n] = 1
        while True:
            while queue:
                a = queue.pop()
                inq[a] = 0
                da = dom[a]
                if not da:
                    return False
                if da & (da - 1) == 0:  # singleton: leaves row and column
                    nd = ~da
                    for p in peers[a]:
                        dp = dom[p]
                        if dp & da:
                            dp &= nd
                            if not dp:
                                return False
                            dom[p] = dp
                            dirty[p // n] = 1
                            dirty[n + p % n] = 1
                            if not inq[p]:
                                inq[p] = 1
                                queue.append(p)
                # a < b: b sits above a's smallest possible value.
                keep = full & ~(((da & -da) << 1) - 1)
                for b in less[a]:
                    db = dom[b]
                    if db & ~keep:
                        db &= keep
                        if not db:
                            return False
                        dom[b] = db
                        dirty[b // n] = 1
                        dirty[n + b % n] = 1
                        if not inq[b]:
                            inq[b] = 1
                            queue.append(b)
                # p < a: p sits below a's largest possible value.
                keep = (1 << (da.bit_length() - 1)) - 1
                for p in greater[a]:
                    dp = dom[p]
                    if dp & ~keep:
                        dp &= keep
                        if not dp:
                            return False
                        dom[p] = dp
                        dirty[p // n] = 1
                        dirty[n + p % n] = 1
                        if not inq[p]:
                            inq[p] = 1
                            queue.append(p)
            # Hidden singles: a value fitting one cell of a unit goes there.
            # Only units where a mask shrank since the last scan can hold one.
            changed = False
            scan = [units[i] for i in range(2 * n) if dirty[i]]
            dirty = bytearray(2 * n)
            for unit in scan:
                once = 0
                twice = 0
                for a in unit:
                    da = dom[a]
                    twice |= once & da
                    once |= da
                if once != full:
                    return False
                singles = once & ~twice
                while singles:
                    bit = singles & -singles
                    singles ^= bit
                    for a in unit:
                        if dom[a] & bit:
                            if dom[a] != bit:
                                dom[a] = bit
                                changed = True
                                dirty[a // n] = 1
                                dirty[n + a % n] = 1
                                if not inq[a]:
                                    inq[a] = 1
                                    queue.append(a)
                            break
            if not changed:
                return True

    def search(dom, queue, initial=False):
        if not propagate(dom, queue, initial):
            return None
        # Branch on the open cell with the fewest values (MRV); ties go to
        # the cell carrying the most inequalities, where a guess prunes most.
        best = -1
        best_bits = 0
        best_cnt = n + 1
        best_deg = -1
        for i, d in enumerate(dom):
            cnt = d.bit_count()
            if cnt > 1:
                deg = len(less[i]) + len(greater[i])
                if cnt < best_cnt or (cnt == best_cnt and deg > best_deg):
                    best = i
                    best_bits = d
                    best_cnt = cnt
                    best_deg = deg
        if best < 0:
            return dom
        bits = best_bits
        while bits:
            bit = bits & -bits
            bits ^= bit
            child = dom[:]
            child[best] = bit
            got = search(child, [best])
            if got is not None:
                return got
        return None

    dom = search(dom0, queue0, True)
    return [d.bit_length() for d in dom]


def main():
    names = []
    try:
        names = [f for f in os.listdir("/input") if f.endswith(".in")]
    except OSError:
        pass
    if names:
        name = sorted(names)[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
    else:
        name = None
        data = sys.stdin.buffer.read()
    nums = list(map(int, data.split()))
    out = []
    pos = 1
    for _ in range(nums[0]):
        n, k = nums[pos], nums[pos + 1]
        pos += 2
        grid = nums[pos:pos + n * n]
        pos += n * n
        ineq = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineq.append((r1 * n + c1, r2 * n + c2))
        sol = solve(n, grid, ineq)
        for r in range(n):
            out.append(" ".join(map(str, sol[r * n:(r + 1) * n])))
    text = "\n".join(out) + "\n"
    if name is not None:
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "w") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
