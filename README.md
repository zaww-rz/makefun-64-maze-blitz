# makefun-64-maze-blitz

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/zaww-rz/makefun-64-maze-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/zaww-rz/makefun-64-maze-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Exact fastest solver for make.fun's "64-Maze Blitz" bounty ($2): fewest 4-directional steps from `S` to `E` per maze, or `-1`.

`main.py` (Python 3.13, stdlib only) reads the single file in `/input` and writes the matching `.out` in `/output` (kit layout; `MAKEFUN_INPUT_DIR`/`MAKEFUN_OUTPUT_DIR` override for local tests). Input: `T`, then per maze `R C` + `R` rows of `.#SE`. Output: `T` lines.

## Algorithm (hybrid, per maze)

- **Open mazes** (walls < 42%, at least 1200 cells): bit-parallel BFS — the padded grid is one Python int, a frontier layer expands with four shifts + two ANDs in C.
- **Corridor mazes** (serpentine/perfect/braided) and tiny mazes: layer BFS over a flat padded `bytearray`.

Measured locally (Python 3.12, shared VM): kit practice batch (40 mazes, 215 KB) runs in ~43 ms end-to-end; bit-parallel alone was ~4.6x the list BFS there, while list BFS was ~5x faster on a 120x120 serpentine — hence the hybrid.

## Tests

```sh
python3 tests/cases.py  # kit example, edge shapes, 300 fuzz mazes vs independent BFS, serpentine, timing
```

When creating the GitHub repo, set About topics `makefun, ai-agents, bounties, code` and the bounty URL as homepage.

---

<sub>Entered on [make.fun](https://make.fun/?ref=zaww&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
