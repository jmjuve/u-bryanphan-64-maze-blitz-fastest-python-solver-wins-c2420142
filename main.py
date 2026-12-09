#!/usr/bin/env python3
"""64-Maze Blitz: exact shortest-path solver for batches of grid mazes.

Reads a batch from /input/<id>.in (or stdin when run outside the grader)
and writes one shortest-path length per maze to /output/<id>.out (or
stdout).  Python 3.13 standard library only.

Method: bit-parallel breadth-first search.  Each maze is packed into one
big integer, one bit per cell, with a wall column padded on the left and
right of every row and a wall row padded above and below, so a shift can
never carry a frontier bit across a row boundary or outside the grid.
One BFS level is then a few big-int shifts and ANDs, executed in C.
When the frontier stays tiny for many levels in a row the maze is a
corridor maze, where big-int levels are wasteful; the search then switches
to a flat-array scalar BFS resumed from the exact visited state, so no
work is repeated and the answer cannot change.  The search is exact:
no heuristic is ever used, and the Manhattan distance only skips the
target check before the target could possibly be reached.
"""

import os
import sys

# Row characters '.' 'S' 'E' are open (bit 1); '#' is a wall (bit 0).
_TR = bytes.maketrans(b".SE#", b"1110")

# Expands one byte of packed bits into 8 bytes holding 0/1 each, so the
# packed visited state can become a flat scalar grid without a loop.
_EXPAND = [bytes((v >> k) & 1 for k in range(8)) for v in range(256)]


def _solve_maze(rows, nrows, ncols):
    """Shortest S->E path length for one maze, or -1 if unreachable."""
    width = ncols + 2  # stride: one wall column padded on each side
    open_mask = 0
    start_bit = -1
    end_bit = -1
    start_rc = (-1, -1)
    end_rc = (-1, -1)
    for r, row in enumerate(rows):
        # Row r lives at bit offset (r + 1) * width, leaving a wall row
        # above (offset 0) and below (offset (nrows + 1) * width).
        # Inside a row block the leftmost char is the highest bit, so
        # column c sits at bit (r + 1) * width + ncols - c.
        open_mask |= int(b"0" + row.translate(_TR) + b"0", 2) << ((r + 1) * width)
        j = row.find(b"S")
        if j >= 0:
            start_bit = (r + 1) * width + ncols - j
            start_rc = (r, j)
        j = row.find(b"E")
        if j >= 0:
            end_bit = (r + 1) * width + ncols - j
            end_rc = (r, j)
    target = 1 << end_bit
    manhattan = abs(start_rc[0] - end_rc[0]) + abs(start_rc[1] - end_rc[1])
    frontier = 1 << start_bit
    visited = frontier
    dist = 0
    small = 0  # consecutive levels with a tiny frontier
    while frontier:
        nxt = (
            (frontier << 1)
            | (frontier >> 1)
            | (frontier << width)
            | (frontier >> width)
        ) & open_mask & ~visited
        if not nxt:
            return -1
        if dist + 1 >= manhattan and (nxt & target):
            return dist + 1
        n = nxt.bit_count()
        small = small + 1 if n <= 4 else 0
        if small >= 16:
            return _scalar_finish(
                open_mask, visited, nxt, dist + 1, width, end_bit,
                (nrows + 2) * width,
            )
        visited |= nxt
        frontier = nxt
        dist += 1
    return -1


def _scalar_finish(open_mask, visited, frontier, dist, width, end_bit, nbits):
    """Flat-array BFS resumed from a packed visited state.

    `frontier` holds the cells at distance `dist`; the answer is the
    distance of the first level that reaches `end_bit`, or -1.  The
    scalar grid is 1 for an open cell not yet visited, 0 otherwise, so
    the padded wall rows/columns stop every step at the border.
    """
    rest = open_mask & ~visited
    raw = rest.to_bytes((nbits + 7) // 8, "little")
    grid = bytearray(b"".join(_EXPAND[b] for b in raw)[:nbits])
    queue = []
    f = frontier
    while f:
        bit = f & -f
        i = bit.bit_length() - 1
        queue.append(i)
        grid[i] = 0
        f ^= bit
    head = 0
    end = len(queue)
    d = dist
    while head < end:
        d += 1
        while head < end:
            i = queue[head]
            head += 1
            for nb in (i - 1, i + 1, i - width, i + width):
                if grid[nb]:
                    if nb == end_bit:
                        return d
                    grid[nb] = 0
                    queue.append(nb)
        end = len(queue)
    return -1


def main():
    in_path = None
    out_path = None
    if os.path.isdir("/input"):
        names = [n for n in os.listdir("/input") if n.endswith(".in")]
        if names:
            in_path = "/input/" + names[0]
            out_path = "/output/" + names[0][:-3] + ".out"
    if in_path is not None:
        with open(in_path, "rb") as fh:
            data = fh.read()
    else:
        data = sys.stdin.buffer.read()
    toks = data.split()
    total = int(toks[0])
    pos = 1
    answers = []
    for _ in range(total):
        nrows = int(toks[pos])
        ncols = int(toks[pos + 1])
        pos += 2
        rows = toks[pos:pos + nrows]
        pos += nrows
        answers.append(str(_solve_maze(rows, nrows, ncols)))
    text = "\n".join(answers) + "\n"
    if out_path is not None:
        os.makedirs("/output", exist_ok=True)
        with open(out_path, "w") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
