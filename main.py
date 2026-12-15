import os
import sys

BIT = {str(i).encode(): 1 << i for i in range(30)}


def _solve_instance(R, C, row_cols, colrows):
    full_uncovered = (1 << C) - 1
    full_avail = (1 << R) - 1

    # conflict[r]: rows sharing at least one column with r (including r).
    # Built lazily per row on first use; 0 means "not built yet"
    # (a real conflict mask always contains r itself, so it is nonzero).
    conflict = [0] * R

    def _cf(r, _row_cols=row_cols, _colrows=colrows, _conflict=conflict):
        cf = _conflict[r]
        if cf == 0:
            m = _row_cols[r]
            cf = 0
            while m:
                lsb = m & -m
                cf |= _colrows[lsb.bit_length() - 1]
                m ^= lsb
            _conflict[r] = cf
        return cf

    memo = {}
    # Scan columns with fewest initial candidates first so dead/unit
    # columns surface early and the scan can stop at the first unit.
    # Pairs of (column bit, candidate-row mask) keep the scan loop free
    # of shifts and list indexing.
    cols_pairs = [
        (1 << c, colrows[c])
        for c in sorted(range(C), key=lambda c: colrows[c].bit_count())
    ]

    def oracle(
        uncovered,
        avail,
        _row_cols=row_cols,
        _colrows=colrows,
        _cols=cols_pairs,
        _memo=memo,
        _conflict=conflict,
    ):
        if uncovered == 0:
            return 0
        key = uncovered | (avail << 30)
        hit = _memo.get(key)
        if hit is not None:
            return None if hit == -1 else hit
        forced = 0
        bc = int.bit_count
        while True:
            if uncovered == 0:
                _memo[key] = forced
                return forced
            cur_key = uncovered | (avail << 30) if forced else key
            if cur_key != key:
                hit = _memo.get(cur_key)
                if hit is not None:
                    if hit == -1:
                        _memo[key] = -1
                        return None
                    wit = forced | hit
                    _memo[key] = wit
                    return wit
            best_cand = 0
            best_cnt = 100
            unit_row = -1
            for cbit, crow in _cols:
                if not uncovered & cbit:
                    continue
                cand = crow & avail
                if cand == 0:
                    _memo[key] = -1
                    return None
                cnt = bc(cand)
                if cnt == 1:
                    unit_row = cand.bit_length() - 1
                    break
                if cnt < best_cnt:
                    best_cnt = cnt
                    best_cand = cand
            if unit_row >= 0:
                forced |= 1 << unit_row
                uncovered &= ~_row_cols[unit_row]
                cf = _conflict[unit_row]
                if cf == 0:
                    m = _row_cols[unit_row]
                    cf = 0
                    while m:
                        lsb = m & -m
                        cf |= _colrows[lsb.bit_length() - 1]
                        m ^= lsb
                    _conflict[unit_row] = cf
                avail &= ~cf
                continue
            cand = best_cand
            while cand:
                lsb = cand & -cand
                r = lsb.bit_length() - 1
                cand ^= lsb
                cf = _conflict[r]
                if cf == 0:
                    m = _row_cols[r]
                    cf = 0
                    while m:
                        l2 = m & -m
                        cf |= _colrows[l2.bit_length() - 1]
                        m ^= l2
                    _conflict[r] = cf
                sub = oracle(uncovered & ~_row_cols[r], avail & ~cf)
                if sub is not None:
                    wit = forced | (1 << r) | sub
                    _memo[key] = wit
                    return wit
            _memo[key] = -1
            return None

    wit = oracle(full_uncovered, full_avail)
    if wit is None:
        return "-1"

    uncovered = full_uncovered
    avail = full_avail
    result = []
    for r in range(R):
        if uncovered == 0:
            break
        bit = 1 << r
        if wit & bit:
            result.append(r)
            uncovered &= ~row_cols[r]
            avail &= ~_cf(r)
            wit &= ~bit
        elif avail & bit:
            sub = oracle(uncovered & ~row_cols[r], avail & ~_cf(r))
            if sub is not None:
                result.append(r)
                uncovered &= ~row_cols[r]
                avail &= ~_cf(r)
                wit = sub
            else:
                avail &= ~bit
    return " ".join(map(str, result))


def solve(data: bytes) -> str:
    if not data.strip():
        return ""
    lines = [ln for ln in data.split(b"\n") if ln.strip()]
    T = int(lines[0].split()[0])
    pos = 1
    out = []
    for _ in range(T):
        hdr = lines[pos].split()
        pos += 1
        R = int(hdr[0])
        C = int(hdr[1])
        row_cols = [0] * R
        colrows = [0] * C
        for i in range(R):
            toks = lines[pos].split()
            pos += 1
            mask = 0
            bit = 1 << i
            for t in toks:
                b = BIT[t]
                mask |= b
                colrows[b.bit_length() - 1] |= bit
            row_cols[i] = mask
        out.append(_solve_instance(R, C, row_cols, colrows))
    return "\n".join(out) + "\n"


def main():
    if os.path.isdir("/input"):
        names = [n for n in os.listdir("/input") if n.endswith(".in")]
        if names:
            name = sorted(names)[0]
            with open(os.path.join("/input", name), "rb") as f:
                data = f.read()
            payload = solve(data).encode()
            os.makedirs("/output", exist_ok=True)
            fd = os.open(
                os.path.join("/output", name[:-3] + ".out"),
                os.O_WRONLY | os.O_CREAT | os.O_TRUNC,
                0o644,
            )
            view = memoryview(payload)
            while view:
                n = os.write(fd, view)
                view = view[n:]
            os.close(fd)
            os._exit(0)
    data = sys.stdin.buffer.read()
    sys.stdout.buffer.write(solve(data).encode())


if __name__ == "__main__":
    main()
