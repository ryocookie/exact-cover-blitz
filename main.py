"""Exact Cover Blitz solver.

For each instance we need the lexicographically smallest exact cover
(sorted row indices compared number by number), or -1.

Key observation: between two covers, look at the smallest row index
where they differ; the cover that contains that row is the smaller
one.  So giving row i the weight 2**(63-i), the lexicographically
smallest cover is exactly the cover with the largest total weight,
and covers can be compared as plain integers.

Search: first a memoized feasibility oracle over the set of
still-uncovered columns (a bitmask, C <= 30): branch on the uncovered
column with the fewest usable rows (a row is usable when all its
columns are still uncovered) and stop at the first completion found.
Then build the answer greedily in row order: include row i exactly
when some exact cover consistent with the rows already chosen
contains it, which the oracle decides.  That yields the
lexicographically smallest cover without enumerating covers, and the
oracle's memo is shared across all the greedy steps.  Duplicate rows
are dropped from the oracle, keeping the smallest index, since
duplicates are interchangeable for feasibility.
"""

import os
import sys

sys.setrecursionlimit(10000)


def solve_instance(rows, ncols):
    """rows: list of column bitmasks.  Return the best cover weight
    (bit 63-i set iff row i is in the cover), or -1 if none exists."""
    # Drop duplicate rows, keeping the smallest index.
    seen = set()
    uniq = []
    for i, m in enumerate(rows):
        if m not in seen:
            seen.add(m)
            uniq.append((m, 1 << (63 - i)))

    # Rows grouped by each column they cover.
    by_col = [[] for _ in range(ncols)]
    for m, w in uniq:
        mm = m
        while mm:
            b = mm & -mm
            by_col[b.bit_length() - 1].append((m, w))
            mm ^= b

    memo = {0: True}
    memo_get = memo.get

    def feasible(mask):
        """True when the columns in `mask` have an exact cover."""
        hit = memo_get(mask)
        if hit is not None:
            return hit
        # Pick the uncovered column with the fewest usable rows.
        # Count first (abandoning a column once it cannot win), and
        # only walk the candidate rows of the chosen column.
        best_col = -1
        best_count = 65
        mm = mask
        while mm:
            b = mm & -mm
            mm ^= b
            col = b.bit_length() - 1
            count = 0
            for m, _w in by_col[col]:
                if m & mask == m:
                    count += 1
                    if count >= best_count:
                        break
            if count == 0:
                memo[mask] = False
                return False
            if count < best_count:
                best_count = count
                best_col = col
                if count == 1:
                    break
        ok = False
        for m, _w in by_col[best_col]:
            if m & mask == m and feasible(mask & ~m):
                ok = True
                break
        memo[mask] = ok
        return ok

    remaining = (1 << ncols) - 1
    if not feasible(remaining):
        return -1
    # Greedy in row order: include row i iff a cover containing it
    # (and every row chosen so far) still exists.
    weight = 0
    for i, m in enumerate(rows):
        if m & remaining == m and feasible(remaining & ~m):
            weight |= 1 << (63 - i)
            remaining &= ~m
            if not remaining:
                break
    return weight


def solve(data):
    """data: bytes of the whole input.  Return the output text."""
    lines = data.split(b"\n")
    pos = 0
    # Skip any leading empty lines (the spec says there are none).
    while pos < len(lines) and not lines[pos].strip():
        pos += 1
    if pos >= len(lines):
        return ""
    t = int(lines[pos])
    pos += 1
    out = []
    for _ in range(t):
        head = lines[pos].split()
        pos += 1
        r, c = int(head[0]), int(head[1])
        rows = []
        for _ in range(r):
            m = 0
            for tok in lines[pos].split():
                m |= 1 << int(tok)
            pos += 1
            rows.append(m)
        weight = solve_instance(rows, c)
        if weight < 0:
            out.append("-1")
        else:
            chosen = [str(i) for i in range(r) if weight >> (63 - i) & 1]
            out.append(" ".join(chosen))
    return "\n".join(out) + "\n"


def main():
    in_dir = "/input"
    names = []
    if os.path.isdir(in_dir):
        names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
    if names:
        name = sorted(names)[0]
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        result = solve(data)
        os.makedirs("/output", exist_ok=True)
        out_name = name[:-3] + ".out"
        with open(os.path.join("/output", out_name), "w") as f:
            f.write(result)
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.write(solve(data))


if __name__ == "__main__":
    main()
