"""Build table.txt: three five-tile pattern heuristics for the 4x4 sliding puzzle.

Each pattern covers five numbered tiles plus the blank (16P6 = 5,765,760
states).  A pattern's table gives the fewest pattern-tile slides needed to
bring those five tiles home.  The three patterns partition the fifteen tiles,
so their distances are disjoint and add up to an admissible heuristic.

The shipped table keeps, for every arrangement of a pattern's five tiles,
the minimum of the pattern distance over the eleven cells the blank can be in.
That value depends only on the arrangement, so it is stored in a flat
base-16 index (p0 + 16*p1 + 256*p2 + 4096*p3 + 65536*p4) where ps is the cell
of the pattern's s-th tile; a slide updates that index by one multiplication.
The minimum over the blank is still a lower bound of the true distance, and
leaving the blank out makes every other pattern's value unchanged by a slide.

Run: python3.13 build_tables.py [table.txt]
"""
import array
import base64
import itertools
import sys
import zlib
from collections import deque

NBR = (
    (1, 4), (0, 2, 5), (1, 3, 6), (2, 7),
    (0, 5, 8), (1, 4, 6, 9), (2, 5, 7, 10), (3, 6, 11),
    (4, 9, 12), (5, 8, 10, 13), (6, 9, 11, 14), (7, 10, 15),
    (8, 13), (9, 12, 14), (10, 13, 15), (11, 14),
)
COMBOS = list(itertools.combinations(range(16), 5))
MASK_OF_COMBO = array.array('H', [0]) * len(COMBOS)
COMBO_OF_MASK = array.array('h', [-1]) * 65536
for _i, _c in enumerate(COMBOS):
    _m = 0
    for _x in _c:
        _m |= 1 << _x
    MASK_OF_COMBO[_i] = _m
    COMBO_OF_MASK[_m] = _i
PERMS = list(itertools.permutations(range(5)))
PERM_OF = {p: i for i, p in enumerate(PERMS)}
WEIGHTS = (1, 16, 256, 4096, 65536)
TABLE_SIZE = 1 << 20


def perm_transitions():
    trans = array.array('B', [0]) * (120 * 25)
    for pi, perm in enumerate(PERMS):
        for j in range(5):
            for j2 in range(5):
                lst = list(perm[:j] + perm[j + 1:])
                lst.insert(j2, perm[j])
                trans[pi * 25 + j * 5 + j2] = PERM_OF[tuple(lst)]
    return trans


def pattern_table(start_cell):
    """0-1 BFS over (five pattern tiles + blank); start cells are the homes."""
    trans = perm_transitions()
    size = len(COMBOS) * 120 * 16
    dist = bytearray([255]) * size
    goal = (COMBO_OF_MASK[31 << start_cell] * 120) * 16 + 15
    dist[goal] = 0
    dq = deque([goal])
    cellpos = []
    for cells in COMBOS:
        cp = [-1] * 16
        for j, c in enumerate(cells):
            cp[c] = j
        cellpos.append(cp)
    while dq:
        s = dq.popleft()
        d = dist[s]
        b = s & 15
        t = s >> 4
        perm = t % 120
        combo = t // 120
        cp = cellpos[combo]
        m = MASK_OF_COMBO[combo]
        nd = d + 1
        for n in NBR[b]:
            j = cp[n]
            if j < 0:
                ns = (t << 4) | n
                if d < dist[ns]:
                    dist[ns] = d
                    dq.appendleft(ns)
            else:
                nm = (m ^ (1 << n)) | (1 << b)
                j2 = 0
                for c in COMBOS[combo]:
                    if c != n and c < b:
                        j2 += 1
                np = trans[perm * 25 + j * 5 + j2]
                ns = ((COMBO_OF_MASK[nm] * 120 + np) << 4) | n
                if nd < dist[ns]:
                    dist[ns] = nd
                    dq.append(ns)
    return dist


def fat_base(dist):
    """Minimum pattern distance over the blank, in flat base-16 index order."""
    fat = bytearray(TABLE_SIZE)
    for ci, cells in enumerate(COMBOS):
        m = MASK_OF_COMBO[ci]
        free = [c for c in range(16) if not (m >> c) & 1]
        row = ci * 120
        for pi, perm in enumerate(PERMS):
            base = (row + pi) * 16
            mn = 255
            for z in free:
                v = dist[base + z]
                if v < mn:
                    mn = v
            fidx = 0
            for j in range(5):
                fidx += cells[j] * WEIGHTS[perm[j]]
            fat[fidx] = mn
    return bytes(fat)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "table.txt"
    blob = bytearray()
    for g in range(3):
        fat = fat_base(pattern_table(g * 5))
        blob.extend(fat)
        print("pattern", g, "max", max(fat), file=sys.stderr)
    text = base64.b64encode(zlib.compress(bytes(blob), 9)).decode()
    with open(out, "w", newline="\n") as f:
        for i in range(0, len(text), 100):
            f.write(text[i:i + 100] + "\n")
    print("wrote", out, len(text), "chars", file=sys.stderr)


if __name__ == "__main__":
    main()
