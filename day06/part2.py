import argparse
import collections
from fractions import Fraction
import math


def build_grid(edges: dict[str, list[str]]) -> tuple[list[list[str]], dict[str, tuple]]:
    adj = {node: set(neighbors) for node, neighbors in edges.items()}
    total = len(adj)
    n = math.isqrt(total)

    def sort_key(node: str):
        return (0, int(node)) if node.isdigit() else (1, node)

    corners = sorted(
        (node for node, nbrs in adj.items() if len(nbrs) == 2),
        key=sort_key,
    )

    grid: list[list[str]] = [[""] * n for _ in range(n)]
    grid_lookup: dict[str,tuple] = {}
    placed: set[str] = set()

    start = corners[0]
    grid[0][0] = start
    placed.add(start)
    grid_lookup[start] = (0, 0)

    right = sorted(adj[start], key=sort_key)[0]
    grid[0][1] = right
    placed.add(right)
    grid_lookup[right] = (0, 1)

    for c in range(2, n):
        expected_deg = 2 if c == n - 1 else 3
        candidates = [
            nb for nb in adj[grid[0][c - 1]]
            if nb not in placed and len(adj[nb]) == expected_deg
        ]
        grid[0][c] = candidates[0]
        placed.add(candidates[0])
        grid_lookup[candidates[0]] = (0, c)

    for r in range(1, n):
        for c in range(n):
            candidates = list(adj[grid[r - 1][c]] - placed)
            node = candidates[0]
            grid[r][c] = node
            placed.add(node)
            grid_lookup[node] = (r, c)

    return grid, grid_lookup


def locate(
    grid_lookup: dict[str, tuple[int, int]],
    actual_position: dict[str, tuple[int, int]],
    target: str,
) -> tuple[Fraction, Fraction]:
    r1, c1 = grid_lookup["1"]
    r2, c2 = grid_lookup["2"]
    r3, c3 = grid_lookup["3"]
    rt, ct = grid_lookup[target]

    dr12, dc12 = r2 - r1, c2 - c1
    dr13, dc13 = r3 - r1, c3 - c1
    dr, dc = rt - r1, ct - c1

    det = dr12 * dc13 - dr13 * dc12
    a = Fraction(dr * dc13 - dr13 * dc, det)
    b = Fraction(dr12 * dc - dr * dc12, det)
    print(a, b)

    x1, y1 = actual_position["1"]
    x2, y2 = actual_position["2"]
    x3, y3 = actual_position["3"]

    x = x1 + a * (x2 - x1) + b * (x3 - x1)
    y = y1 + a * (y2 - y1) + b * (y3 - y1)
    return x, y


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("p1")
    parser.add_argument("p2")
    parser.add_argument("p3")
    parser.add_argument("lookup")
    parser.add_argument("--example")
    args = parser.parse_args()
    filename = "input.txt"
    if args.example:
        filename = f"example{args.example}.txt"

    actual_position: dict[str, tuple] = {}
    actual_position["1"] = tuple(int(v) for v in args.p1.split(","))
    actual_position["2"] = tuple(int(v) for v in args.p2.split(","))
    actual_position["3"] = tuple(int(v) for v in args.p3.split(","))

    with open(filename, "r") as file:
        program_input = [line.strip() for line in file if line.strip()]

    edges = collections.defaultdict(list)
    for line in program_input:
        pt1, pts = line.split("-")
        pt1 = pt1.strip()
        for pt2 in pts.split(","):
            pt2 = pt2.strip()
            edges[pt1].append(pt2)
            edges[pt2].append(pt1)
    edges = dict(edges)

    _, grid_lookup = build_grid(edges)
    x, y = locate(grid_lookup, actual_position, args.lookup)
    print(f"{x},{y}")

    return 0


if __name__ == '__main__':
    raise SystemExit(main())
