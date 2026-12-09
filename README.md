# 64-Maze Blitz: Fastest Python Solver Wins

[![64-Maze Blitz on make.fun](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/jmjuve/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard)

An exact shortest-path solver for batches of grid mazes, written in
Python 3.13 using only the standard library. For each maze it finds the
fewest 4-directional steps from `S` to `E`, or `-1` when `E` cannot be
reached.

## How it works

Each maze is packed into one big integer, one bit per cell, with a wall
column padded on the left and right of every row and a wall row padded
above and below. One breadth-first-search level is then a handful of
big-integer shifts and ANDs, which run in C. When the frontier stays at
four cells or fewer for sixteen straight levels the maze is a corridor
maze, and the search switches to a flat-array scalar BFS resumed from
the exact visited state, so no work is repeated and the answer cannot
change. The search is exact — no heuristic is ever used.

## Usage

The grader runs one test at a time: it places the batch at
`/input/<id>.in` and the program writes its answers to
`/output/<id>.out`. Input format: the first line holds `T`, the number
of mazes; each maze then has a line `R C` followed by `R` lines of
exactly `C` characters (`.` open, `#` wall, `S` start, `E` exit). The
output is one line per maze, the fewest steps or `-1`.

```sh
python3 main.py
```

Run outside the grader it reads the same batch format from standard
input and writes the answers to standard output.

[![Reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/jmjuve/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

## License

MIT — see `LICENSE`.
