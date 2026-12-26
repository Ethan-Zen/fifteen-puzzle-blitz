"""Optimal solver for 4x4 sliding puzzles (make.fun "Sliding 15-Puzzle Blitz").

Reads every board of /input/<id>.in (four lines of four numbers per board,
0 is the blank) and writes the fewest moves for each board, one per line, to
/output/<id>.out.  When MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR are set they
are used instead of /input and /output.

Method: three disjoint five-tile pattern tables (each five tiles plus the
blank, built by build_tables.py) give an admissible lower bound whose terms
add up.  Every pattern value is indexed by a flat base-16 index of the five
tile cells, so one slide changes one index by a single addition.  An
iterative-deepening A* search over the 64-bit board state (4 bits per cell)
proves the minimum: a bound is only raised once every node within it has
been exhausted, and the answer is the depth at which the search completes.
"""
import base64
import os
import sys
import zlib

sys.setrecursionlimit(10000)

NBR = (
    (1, 4), (0, 2, 5), (1, 3, 6), (2, 7),
    (0, 5, 8), (1, 4, 6, 9), (2, 5, 7, 10), (3, 6, 11),
    (4, 9, 12), (5, 8, 10, 13), (6, 9, 11, 14), (7, 10, 15),
    (8, 13), (9, 12, 14), (10, 13, 15), (11, 14),
)
CELL_WEIGHT = [0] * 16
GROUP = [0] * 16
for _t in range(1, 16):
    GROUP[_t] = (_t - 1) // 5
    CELL_WEIGHT[_t] = 16 ** ((_t - 1) % 5)
SHIFT = tuple(4 * i for i in range(16))
# a slide of tile t from cell n into the blank at cell z flips exactly those
# two nibbles: st ^ (t * SLIDE[z][n])
SLIDE = tuple(tuple((1 << (4 * z)) + (1 << (4 * n)) for n in range(16)) for z in range(16))


def load_tables():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "table.txt"), "r", encoding="ascii") as f:
        blob = zlib.decompress(base64.b64decode(f.read()))
    n = len(blob) // 3
    return blob[:n], blob[n:2 * n], blob[2 * n:]


def parse_boards(text):
    nums = [int(x) for x in text.split()]
    boards = []
    for i in range(0, len(nums) - 15, 16):
        board = nums[i:i + 16]
        state = 0
        blank = 0
        for c in range(16):
            v = board[c]
            state |= v << (4 * c)
            if v == 0:
                blank = c
        boards.append((state, blank))
    return boards


def solve_boards(boards, tabs):
    """Iterative-deepening A* per board; returns the proven minimum lengths."""
    T0, T1, T2 = tabs
    GRP = GROUP
    CW = CELL_WEIGHT
    NB = NBR
    SH = SHIFT
    SL = SLIDE
    out = []
    for state, blank in boards:
        i0 = i1 = i2 = 0
        for c in range(16):
            v = (state >> (4 * c)) & 15
            if v:
                g = GRP[v]
                if g == 0:
                    i0 += CW[v] * c
                elif g == 1:
                    i1 += CW[v] * c
                else:
                    i2 += CW[v] * c
        h = T0[i0] + T1[i1] + T2[i2]
        if h == 0:
            out.append(0)
            continue
        bound = h
        while True:
            seen = {state: 0}
            nb = [1 << 30]

            def dfs(st, z, pz, dep, heur, a0, a1, a2,
                    T0=T0, T1=T1, T2=T2, GRP=GRP, CW=CW, NB=NB, SH=SH, SL=SL,
                    seen=seen, nb=nb, bound=bound):
                nd = dep + 1
                for n in NB[z]:
                    if n == pz:
                        continue
                    t = (st >> SH[n]) & 15
                    ns = st ^ (t * SL[z][n])
                    d = z - n
                    g = GRP[t]
                    if g == 0:
                        j0 = a0 + d * CW[t]
                        nh = heur - T0[a0] + T0[j0]
                        j1 = a1
                        j2 = a2
                    elif g == 1:
                        j1 = a1 + d * CW[t]
                        nh = heur - T1[a1] + T1[j1]
                        j0 = a0
                        j2 = a2
                    else:
                        j2 = a2 + d * CW[t]
                        nh = heur - T2[a2] + T2[j2]
                        j0 = a0
                        j1 = a1
                    f = nd + nh
                    if f > bound:
                        if f < nb[0]:
                            nb[0] = f
                        continue
                    if nh == 0:
                        return nd
                    old = seen.get(ns)
                    if old is not None and old <= nd:
                        continue
                    seen[ns] = nd
                    r = dfs(ns, n, z, nd, nh, j0, j1, j2)
                    if r:
                        return r
                return 0

            ans = dfs(state, blank, -1, 0, h, i0, i1, i2)
            if ans:
                out.append(ans)
                break
            bound = nb[0]
            if bound >= (1 << 30):
                raise RuntimeError("unsolvable board")
    return out


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    tabs = load_tables()
    names = sorted(x for x in os.listdir(in_dir) if x.endswith(".in"))
    os.makedirs(out_dir, exist_ok=True)
    for name in names:
        with open(os.path.join(in_dir, name), "r", encoding="utf-8") as f:
            boardtext = f.read()
        answers = solve_boards(parse_boards(boardtext), tabs)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w", encoding="utf-8", newline="\n") as f:
            for a in answers:
                f.write("%d\n" % a)


if __name__ == "__main__":
    main()
