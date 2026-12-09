"""Fast exact shortest-path solver for batches of grid mazes.

Reads a batch from /input/<id>.in and writes one answer per maze to
/output/<id>.out (the grading mode). When no /input file exists it reads
the batch from stdin and prints the answers to stdout, so the listing's
free-sample check (python3 main.py < sample.txt) works too.

Method: bidirectional breadth-first search on a flat grid padded with
walls. The grid is stored as one list of ints: 0 = open and unvisited,
1 = wall, >1 = visited from S (value = distance + 2), <0 = visited from
E (value = -(distance + 2)). Expanding the smaller frontier first keeps
the explored area near half of a one-sided search, and a side whose
frontier empties proves the maze unreachable without exploring the
other side's whole component.
"""

import os
import sys

# Translate table: '#' -> 1 (wall), everything else -> 0 (open).
_TAB = bytearray(256)
_TAB[35] = 1  # ord('#')
TAB = bytes(_TAB)

INF = 1 << 30


def solve_batch(data):
    toks = data.split()
    if not toks:
        return []
    t = int(toks[0])
    i = 1
    out = []
    for _ in range(t):
        r = int(toks[i])
        c = int(toks[i + 1])
        i += 2
        w = c + 2
        n = (r + 2) * w
        # Flat distance array, walls pre-marked with 1, open cells 0.
        d = [1] * n
        s = -1
        e = -1
        for row_i in range(r):
            row = toks[i]
            i += 1
            base = (row_i + 1) * w
            d[base + 1:base + 1 + c] = row.translate(TAB)
            j = row.find(83)  # 'S'
            if j >= 0:
                s = base + 1 + j
            j = row.find(69)  # 'E'
            if j >= 0:
                e = base + 1 + j
        d[s] = 2
        d[e] = -2
        fs = [s]
        fe = [e]
        ds = 0
        de = 0
        best = INF
        while fs and fe:
            if min(ds, de) + 1 >= best:
                break
            if len(fs) <= len(fe):
                nd = ds + 3
                new = []
                append = new.append
                for u in fs:
                    v = u - 1
                    dv = d[v]
                    if dv <= 0:
                        if dv:
                            cand = ds - dv - 1
                            if cand < best:
                                best = cand
                        else:
                            d[v] = nd
                            append(v)
                    v = u + 1
                    dv = d[v]
                    if dv <= 0:
                        if dv:
                            cand = ds - dv - 1
                            if cand < best:
                                best = cand
                        else:
                            d[v] = nd
                            append(v)
                    v = u - w
                    dv = d[v]
                    if dv <= 0:
                        if dv:
                            cand = ds - dv - 1
                            if cand < best:
                                best = cand
                        else:
                            d[v] = nd
                            append(v)
                    v = u + w
                    dv = d[v]
                    if dv <= 0:
                        if dv:
                            cand = ds - dv - 1
                            if cand < best:
                                best = cand
                        else:
                            d[v] = nd
                            append(v)
                fs = new
                ds += 1
            else:
                nd = -(de + 3)
                new = []
                append = new.append
                for u in fe:
                    v = u - 1
                    dv = d[v]
                    if dv == 0:
                        d[v] = nd
                        append(v)
                    elif dv > 1:
                        cand = de + dv - 1
                        if cand < best:
                            best = cand
                    v = u + 1
                    dv = d[v]
                    if dv == 0:
                        d[v] = nd
                        append(v)
                    elif dv > 1:
                        cand = de + dv - 1
                        if cand < best:
                            best = cand
                    v = u - w
                    dv = d[v]
                    if dv == 0:
                        d[v] = nd
                        append(v)
                    elif dv > 1:
                        cand = de + dv - 1
                        if cand < best:
                            best = cand
                    v = u + w
                    dv = d[v]
                    if dv == 0:
                        d[v] = nd
                        append(v)
                    elif dv > 1:
                        cand = de + dv - 1
                        if cand < best:
                            best = cand
                fe = new
                de += 1
        out.append(str(best if best != INF else -1))
    return out


def main():
    in_name = None
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    for nm in names:
        if nm.endswith(".in"):
            in_name = nm
            break
    if in_name is not None:
        with open("/input/" + in_name, "rb") as f:
            data = f.read()
        answers = solve_batch(data)
        try:
            os.makedirs("/output", exist_ok=True)
        except OSError:
            pass
        out_name = in_name[:-3] + ".out"
        with open("/output/" + out_name, "wb") as f:
            f.write(("\n".join(answers) + "\n").encode())
    else:
        data = sys.stdin.buffer.read()
        answers = solve_batch(data)
        sys.stdout.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
