"""64-Maze Blitz — fastest exact solver (Python 3.13, stdlib only).
Revision note: hybrid bit-parallel/list BFS, verified against fuzz cases.

Reads the single batch file in $MAKEFUN_INPUT_DIR (default /input) and
writes answers to the matching .out file in $MAKEFUN_OUTPUT_DIR
(default /output), per the bounty kit: stdin is closed, stdout ignored.

Input:  T, then per maze "R C" and R rows of '.', '#', 'S', 'E'.
Output: T lines, fewest 4-directional steps from S to E, or -1.

Algorithm (hybrid, chosen per maze by size and wall density):
  * Open mazes: bit-parallel BFS. The padded grid is one Python int;
    a whole frontier layer expands with four shifts and two ANDs, all
    in C. Wins big when the answer is short (open/room/cave/random
    mazes, unreachable pockets in open grids).
  * Corridor mazes (serpentine / perfect / braided, wall density
    >= 42%) and tiny mazes: classic layer BFS over a flat padded
    bytearray, where a one-cell frontier makes bit-parallel layers
    wasteful. Measured locally: bit-parallel is ~5x faster on the
    kit practice batch, list BFS ~5x faster on a 120x120 serpentine.
"""

import os

_TRANS = bytes.maketrans(b".#SE", b"1011")


def _solve_bit(rows, r, c):
    w = c + 2
    pad = b"0" * w
    bits = pad + b"".join(b"0" + row.translate(_TRANS) + b"0" for row in rows) + pad
    open_mask = int(bits, 2)
    total = len(bits)
    flat = b"".join(rows)
    sr, sc = divmod(flat.find(83), c)   # 'S'
    er, ec = divmod(flat.find(69), c)   # 'E'
    frontier = 1 << (total - 1 - ((sr + 1) * w + sc + 1))
    target = 1 << (total - 1 - ((er + 1) * w + ec + 1))
    visited = frontier
    dist = 0
    while frontier:
        frontier = (
            (frontier << 1) | (frontier >> 1) | (frontier << w) | (frontier >> w)
        ) & open_mask & ~visited
        dist += 1
        if frontier & target:
            return dist
        visited |= frontier
    return -1


def _solve_list(rows, r, c):
    w = c + 2
    wall = b"#" * w
    grid = bytearray(wall)
    for row in rows:
        grid += b"#" + row + b"#"
    grid += wall
    start = grid.find(83)
    goal = grid.find(69)
    grid[start] = 35  # mark visited as wall
    frontier = [start]
    dist = 0
    while frontier:
        dist += 1
        nxt = []
        append = nxt.append
        for p in frontier:
            for q in (p - 1, p + 1, p - w, p + w):
                if q == goal:
                    return dist
                if grid[q] != 35:
                    grid[q] = 35
                    append(q)
        frontier = nxt
    return -1


def solve(data):
    lines = data.split(b"\n")
    t = int(lines[0])
    i = 1
    out = []
    for _ in range(t):
        r, c = map(int, lines[i].split())
        i += 1
        rows = lines[i:i + r]
        i += r
        walls = 0
        for row in rows:
            walls += row.count(35)
        if r * c < 1200 or walls * 100 >= 42 * r * c:
            out.append(_solve_list(rows, r, c))
        else:
            out.append(_solve_bit(rows, r, c))
    return "\n".join(map(str, out)) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-2] + "out"), "w") as fh:
        fh.write(solve(data))


if __name__ == "__main__":
    main()
