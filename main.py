"""Futoshiki solver: bitmask domains, propagation, MRV branching."""

import os


def propagate(dom, n, less, greater):
    """Shrink candidate bitmasks until stable; return None on a dead end."""
    changed = True
    while changed:
        changed = False
        # A settled value leaves every other cell in its row and column.
        for i, d in enumerate(dom):
            if d and not (d & (d - 1)):
                r, c = divmod(i, n)
                for j in range(n):
                    for k in (r * n + j, j * n + c):
                        if k != i and dom[k] & d:
                            dom[k] &= ~d
                            if not dom[k]:
                                return None
                            changed = True
        # a < b: a stays below b's largest option, b above a's smallest.
        for a, b in less:
            da, db = dom[a], dom[b]
            if not da or not db:
                return None
            hi_b = db.bit_length()          # largest value still in db
            lo_a = (da & -da).bit_length()  # smallest value still in da
            na = da & ((1 << (hi_b - 1)) - 1)
            nb = db & ~((1 << lo_a) - 1)
            if not na or not nb:
                return None
            if na != da:
                dom[a] = na
                changed = True
            if nb != db:
                dom[b] = nb
                changed = True
    return dom


def solve(n, grid, less):
    full = (1 << n) - 1
    dom = [((1 << (v - 1)) if v else full) for row in grid for v in row]

    def search(dom):
        dom = propagate(dom[:], n, less, None)
        if dom is None:
            return None
        # Branch on the unsettled cell with the fewest candidates (MRV).
        best, best_count = -1, n + 1
        for i, d in enumerate(dom):
            cnt = bin(d).count("1")
            if 1 < cnt < best_count:
                best, best_count = i, cnt
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d &= d - 1
            nxt = dom[:]
            nxt[best] = bit
            got = search(nxt)
            if got is not None:
                return got
        return None

    solved = search(dom)
    return [solved[i].bit_length() for i in range(n * n)]


def main():
    in_dir = "/input"
    name = os.listdir(in_dir)[0]
    data = list(map(int, open(os.path.join(in_dir, name)).read().split()))
    it = iter(data)
    t = next(it)
    out_lines = []
    for _ in range(t):
        n = next(it)
        k = next(it)
        grid = [[next(it) for _ in range(n)] for _ in range(n)]
        less = []
        for _ in range(k):
            r1, c1, r2, c2 = next(it), next(it), next(it), next(it)
            less.append((r1 * n + c1, r2 * n + c2))
        flat = solve(n, grid, less)
        for r in range(n):
            out_lines.append(" ".join(map(str, flat[r * n:(r + 1) * n])))
    os.makedirs("/output", exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join("/output", out_name), "w") as f:
        f.write("\n".join(out_lines) + "\n")


if __name__ == "__main__":
    main()
