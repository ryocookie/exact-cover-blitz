import os
import sys


def solve_one(masks, r_count, c_count):
    full = (1 << c_count) - 1
    if full == 0:
        return []
    col_rows = [[] for _ in range(c_count)]
    for i, m in enumerate(masks):
        mm = m
        while mm:
            b = mm & -mm
            col_rows[b.bit_length() - 1].append(i)
            mm ^= b
    # Any column no row covers makes it impossible.
    for rows in col_rows:
        if not rows:
            return None

    fail = set()

    def exists(covered, start):
        if covered == full:
            return True
        key = (covered, start)
        if key in fail:
            return False
        # Pick the uncovered column with the fewest usable rows (MRV).
        best = None
        uncovered = full & ~covered
        u = uncovered
        while u:
            b = u & -u
            c = b.bit_length() - 1
            u ^= b
            cand = [r for r in col_rows[c]
                    if r > start and not masks[r] & covered]
            if not cand:
                fail.add(key)
                return False
            if best is None or len(cand) < len(best):
                best = cand
                if len(cand) == 1:
                    break
        # Larger rows first tends to reach a cover sooner.
        best.sort(key=lambda r: -masks[r].bit_count())
        for r in best:
            if exists(covered | masks[r], start):
                return True
        fail.add(key)
        return False

    # Greedy in row order gives the lexicographically smallest sorted
    # solution: take row i iff some exact cover extends the rows taken
    # so far using i and rows after it.
    covered = 0
    chosen = []
    for i in range(r_count):
        if covered == full:
            break
        m = masks[i]
        if m & covered:
            continue
        if exists(covered | m, i):
            chosen.append(i)
            covered |= m
    if covered != full:
        return None
    return chosen



def solve_text(text):
    lines = text.splitlines()
    # Drop leading blank lines.
    idx = 0
    while idx < len(lines) and not lines[idx].strip():
        idx += 1
    if idx >= len(lines):
        return ""
    t = int(lines[idx].split()[0])
    idx += 1
    out = []
    for _ in range(t):
        while idx < len(lines) and not lines[idx].strip():
            idx += 1
        if idx >= len(lines):
            break
        parts = lines[idx].split()
        idx += 1
        r_count = int(parts[0])
        c_count = int(parts[1])
        masks = []
        for _ in range(r_count):
            if idx < len(lines):
                row = lines[idx]
                idx += 1
            else:
                row = ""
            m = 0
            for tok in row.split():
                m |= 1 << int(tok)
            masks.append(m)
        sol = solve_one(masks, r_count, c_count)
        out.append("-1" if sol is None else " ".join(map(str, sol)))
    return "\n".join(out) + ("\n" if out else "")


def main():
    try:
        names = [n for n in os.listdir("/input") if n.endswith(".in")]
    except OSError:
        names = []
    if names:
        try:
            os.makedirs("/output", exist_ok=True)
        except OSError:
            pass
        for name in names:
            with open("/input/" + name, "r") as f:
                text = f.read()
            with open("/output/" + name[:-3] + ".out", "w") as f:
                f.write(solve_text(text))
    else:
        sys.stdout.write(solve_text(sys.stdin.read()))


if __name__ == "__main__":
    main()
