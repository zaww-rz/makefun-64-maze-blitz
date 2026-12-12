"""Kit examples + edge cases + fuzz vs an independent BFS + timing."""
import os, random, subprocess, sys, tempfile, time
from collections import deque

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(inp: bytes) -> str:
    with tempfile.TemporaryDirectory() as td:
        i, o = os.path.join(td, "in"), os.path.join(td, "out")
        os.makedirs(i); os.makedirs(o)
        open(os.path.join(i, "t.in"), "wb").write(inp)
        env = dict(os.environ, MAKEFUN_INPUT_DIR=i, MAKEFUN_OUTPUT_DIR=o)
        subprocess.run([sys.executable, os.path.join(ROOT, "main.py")],
                       env=env, check=True, timeout=60)
        return open(os.path.join(o, "t.out")).read()


def ref(grid):
    R, C = len(grid), len(grid[0])
    s = next((r, c) for r in range(R) for c in range(C) if grid[r][c] == "S")
    e = next((r, c) for r in range(R) for c in range(C) if grid[r][c] == "E")
    dist = {s: 0}; q = deque([s])
    while q:
        r, c = q.popleft()
        if (r, c) == e:
            return dist[(r, c)]
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and grid[nr][nc] != "#" \
                    and (nr, nc) not in dist:
                dist[(nr, nc)] = dist[(r, c)] + 1
                q.append((nr, nc))
    return -1


# Kit example 1 (verbatim) and edge shapes: diagonal-only, boxed S, corridors.
assert run(b"2\n4 5\nS.#..\n..#..\n.#..E\n.....\n3 3\nS#E\n###\n...\n") == "8\n-1\n"
assert run(b"4\n2 2\nSE\n..\n2 2\nS#\n#E\n2 120\nS" + b"." * 118 + b"E\n" +
           b"#" * 120 + b"\n120 2\n" + b"S#\n" + b".#\n" * 118 + b"E#\n") \
    == "1\n-1\n119\n119\n"

# Fuzz: 300 random mazes (both solver branches: sizes/densities vary).
random.seed(20261212)
grids, batch = [], []
for _ in range(300):
    R, C = random.randint(2, 60), random.randint(2, 60)
    p = random.choice([0.0, 0.1, 0.3, 0.45, 0.6])
    g = [["#" if random.random() < p else "." for _ in range(C)] for _ in range(R)]
    cells = [(r, c) for r in range(R) for c in range(C)]
    (sr, sc), (er, ec) = random.sample(cells, 2)
    g[sr][sc], g[er][ec] = "S", "E"
    grids.append(g)
for chunk_start in range(0, 300, 64):  # T <= 64 per batch
    chunk = grids[chunk_start:chunk_start + 64]
    inp = f"{len(chunk)}\n" + "".join(
        f"{len(g)} {len(g[0])}\n" + "\n".join("".join(r) for r in g) + "\n"
        for g in chunk)
    want = "".join(f"{ref(g)}\n" for g in chunk)
    assert run(inp.encode()) == want, chunk_start

# Serpentine 120x120 (list branch) and open 120x120 (bit branch).
g = [["."] * 120 for _ in range(120)]
for r in range(1, 120, 2):
    g[r] = ["#"] * 120
    g[r][119 if (r // 2) % 2 == 0 else 0] = "."
g[0][0], g[118][0] = "S", "E"
inp = ("1\n120 120\n" + "\n".join("".join(r) for r in g) + "\n").encode()
assert run(inp) == f"{ref(g)}\n"
g = [["."] * 120 for _ in range(120)]; g[0][0], g[119][119] = "S", "E"
inp = ("19\n" + "120 120\n" + "\n".join("".join(r) for r in g) + "\n") .encode() \
    if False else ("19\n" + ("120 120\n" + "\n".join("".join(r) for r in g) + "\n") * 19).encode()
t0 = time.perf_counter(); out = run(inp); dt = time.perf_counter() - t0
assert out == "238\n" * 19
print(f"ok: examples + 300 fuzz mazes + serpentine; 19x open 120x120 in {dt:.2f}s")
