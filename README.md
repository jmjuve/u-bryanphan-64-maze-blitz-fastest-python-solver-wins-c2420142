# 64-Maze Blitz: Fastest Python Solver Wins

[![64-Maze Blitz](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/jmjuve/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard)
[![Reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/jmjuve/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Exact shortest-path solver for batches of grid mazes, Python 3.13 standard
library only. Reads the batch from `/input/<id>.in`, writes one answer per
maze to `/output/<id>.out`: the fewest 4-directional steps from `S` to `E`,
or `-1` when `E` cannot be reached.

## How it works

- **Bit-parallel BFS.** Each maze is packed into one big integer, one bit
  per cell, with wall-padded columns so no column masks are needed. One
  BFS level is a handful of big-int shifts and ANDs, which run at C speed.
- **Corridor switch.** If the frontier stays tiny (4 cells or fewer) for
  16 straight levels, the maze is a corridor maze (serpentine, perfect,
  braided), and the search switches to a flat-array scalar BFS, resuming
  from the exact visited state — no work is repeated, no answer changes.
- **Exact, never heuristic.** Every answer is the true shortest path;
  unreachable mazes answer `-1`.

## Local results

- All 3 public kit examples pass byte-for-byte (`ex1-brief`, `ex2-edges`,
  `p1-practice`).
- 3,835 random fuzz mazes plus 12 hand-made edge cases (2x2, 2x120 and
  120x2 corridors, diagonal-only `E`, boxed-in `S`) match a brute-force
  BFS with 0 mismatches.
- Practice test (40 mazes, ~212,000 cells): ~10 ms of solver CPU on this
  machine; hidden-shape suites (open grids, serpentine, perfect mazes,
  dense walls, rooms, caves) all run in ~0.5–50 ms per test batch.

## Usage

The grader runs `python3 main.py` with the test batch as the only file in
`/input`. No third-party packages, no network, no input on stdin.
