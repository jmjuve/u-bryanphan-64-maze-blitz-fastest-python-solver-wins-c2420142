"""64-Maze Blitz: exact shortest-path solver, Python 3.13 stdlib only.

Reads the single batch file from /input/<id>.in and writes one answer per
maze to /output/<id>.out: the fewest 4-directional steps from 'S' to 'E',
or -1 when 'E' cannot be reached.

Method: bit-parallel BFS over a 1-bit-per-cell packed integer (one bit per
grid cell, with wall-padded columns so no column masks are needed). Each
BFS level is a handful of big-int shifts and ANDs, which run at C speed.
If the frontier stays tiny (4 cells or fewer) for 16 straight levels, the
maze is a corridor maze, and the search switches to a flat-array scalar
BFS, resuming from the exact visited state. The solver is exact, never
heuristic: every answer is the true shortest path.
"""

import os

T10 = bytes.maketrans(b".SE#", b"1110")
EXP = tuple(bytes(((v >> j) & 1) for j in range(7, -1, -1)) for v in range(256))


def _scalar(g, w, frontier, d, target_k):
    """Flat-array BFS on bytearray g (1 = open and unvisited, 0 = wall or
    visited), padded width w. frontier holds flat indices at distance d."""
    cur = frontier
    while cur:
        d += 1
        nxt = []
        ap = nxt.append
        for u in cur:
            v = u - 1
            if g[v]:
                if v == target_k:
                    return d
                g[v] = 0
                ap(v)
            v = u + 1
            if g[v]:
                if v == target_k:
                    return d
                g[v] = 0
                ap(v)
            v = u - w
            if g[v]:
                if v == target_k:
                    return d
                g[v] = 0
                ap(v)
            v = u + w
            if g[v]:
                if v == target_k:
                    return d
                g[v] = 0
                ap(v)
        cur = nxt
    return -1


def _solve_maze(rows, r, c):
    w = c + 2
    pad = b"0" * w
    s = pad + b"0" + b"00".join(row.translate(T10) for row in rows) + b"0" + pad
    n = len(s)  # (r + 2) * w bits: top/bottom wall rows keep scalar indexing safe
    openb = int(s, 2)
    block = b"".join(rows)
    ps = block.find(b"S")
    pe = block.find(b"E")
    sr, sc = divmod(ps, c)
    er, ec = divmod(pe, c)
    ks = (sr + 1) * w + sc + 1
    ke = (er + 1) * w + ec + 1
    mh = abs(sr - er) + abs(sc - ec)
    target = 1 << (n - 1 - ke)
    f = 1 << (n - 1 - ks)
    unvis = openb ^ f  # open cells not yet visited (seen is a subset of open)
    d = 0
    tiny = 0
    while f:
        if f.bit_count() <= 4:
            tiny += 1
            if tiny >= 16 and d >= 16:
                # Corridor maze: switch to the scalar BFS, keeping the exact
                # visited state. unvis holds open-unvisited bits, most
                # significant bit first; expand each byte to eight cells.
                nb = (n + 7) // 8
                raw = unvis.to_bytes(nb, "big")
                over = 8 * nb - n  # leading zero bits are not cells
                g = bytearray(b"".join(EXP[b] for b in raw)[over:over + n])
                frontier = []
                ff = f
                while ff:
                    b = ff & -ff
                    frontier.append(n - 1 - (b.bit_length() - 1))
                    ff ^= b
                return _scalar(g, w, frontier, d, ke)
        else:
            tiny = 0
        d += 1
        new = ((f << 1) | (f >> 1) | (f << w) | (f >> w)) & unvis
        if d >= mh and (new & target):
            return d
        if not new:
            return -1
        unvis ^= new
        f = new
    return -1


def main():
    names = os.listdir("/input")
    name = None
    for x in names:
        if x.endswith(".in"):
            name = x
            break
    if name is None:
        name = names[0]
    with open("/input/" + name, "rb") as fh:
        data = fh.read()
    lines = data.split(b"\n")
    t = int(lines[0])
    out = []
    i = 1
    for _ in range(t):
        r, c = lines[i].split()
        r = int(r)
        c = int(c)
        i += 1
        rows = lines[i:i + r]
        i += r
        out.append(_solve_maze(rows, r, c))
    os.makedirs("/output", exist_ok=True)
    outid = name[:-3] if name.endswith(".in") else name
    with open("/output/" + outid + ".out", "wb") as fh:
        fh.write("\n".join(str(x) for x in out).encode() + b"\n")


if __name__ == "__main__":
    main()
