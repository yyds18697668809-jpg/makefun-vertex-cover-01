import os
import sys
from pathlib import Path


def solve_one(n, adj):
    # adj: list of neighbor bitmasks. Returns minimum vertex cover size.
    # Branch and bound: degree-1 reduction, maximal-matching lower bound,
    # branch on a max-degree vertex (take it, or take all its neighbours).
    best = [n]

    # greedy upper bound
    alive = (1 << n) - 1
    cover = 0
    a = adj[:]
    while True:
        v = -1
        d = 0
        m = alive
        while m:
            lsb = m & -m
            i = lsb.bit_length() - 1
            deg = (a[i] & alive).bit_count()
            if deg > d:
                d, v = deg, i
            m ^= lsb
        if v < 0 or d == 0:
            break
        cover += 1
        alive &= ~(1 << v)
    best[0] = cover

    sys.setrecursionlimit(10000)

    def rec(alive, taken):
        # strip isolated vertices
        while True:
            m = alive
            changed = False
            while m:
                lsb = m & -m
                i = lsb.bit_length() - 1
                if adj[i] & alive == 0:
                    alive &= ~lsb
                    changed = True
                m ^= lsb
            if not changed:
                break
        if alive == 0:
            if taken < best[0]:
                best[0] = taken
            return
        if taken >= best[0]:
            return
        # degree-1 reduction: take the neighbour
        m = alive
        while m:
            lsb = m & -m
            i = lsb.bit_length() - 1
            nb = adj[i] & alive
            if nb and nb & (nb - 1) == 0:
                j = nb.bit_length() - 1
                rec(alive & ~(1 << j), taken + 1)
                return
            m ^= lsb
        # maximal matching lower bound + pick max-degree vertex
        used = 0
        matching = 0
        vmax, dmax = -1, -1
        m = alive
        while m:
            lsb = m & -m
            i = lsb.bit_length() - 1
            nb = adj[i] & alive
            deg = nb.bit_count()
            if deg > dmax:
                dmax, vmax = deg, i
            if not (used >> i) & 1:
                cand = nb & ~used
                if cand:
                    j = (cand & -cand).bit_length() - 1
                    used |= (1 << i) | (1 << j)
                    matching += 1
            m ^= lsb
        if taken + matching >= best[0]:
            return
        nb = adj[vmax] & alive
        # branch 1: take vmax
        rec(alive & ~(1 << vmax), taken + 1)
        # branch 2: take all neighbours of vmax
        k = nb.bit_count()
        if taken + k < best[0]:
            rec(alive & ~nb & ~(1 << vmax), taken + k)

    rec((1 << n) - 1, 0)
    return best[0]


def main():
    os.umask(0o22)
    inp = next(Path("/input").glob("*.in"))
    data = list(map(int, inp.read_bytes().split()))
    it = iter(data)
    t = next(it, 0)
    out = []
    for _ in range(t):
        n = next(it)
        m = next(it)
        adj = [0] * n
        for _ in range(m):
            u = next(it)
            v = next(it)
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        out.append(str(solve_one(n, adj)))
    dest = Path("/output") / (inp.stem + ".out")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n".join(out) + ("\n" if out else ""), encoding="utf-8")


if __name__ == "__main__":
    main()
