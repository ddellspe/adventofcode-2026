import argparse
import collections
import math


def build_grid(edges: dict[str, list[str]]) -> list[list[str]]:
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
    placed: set[str] = set()

    start = corners[0]
    grid[0][0] = start
    placed.add(start)

    right = sorted(adj[start], key=sort_key)[0]
    grid[0][1] = right
    placed.add(right)

    for c in range(2, n):
        expected_deg = 2 if c == n - 1 else 3
        candidates = [
            nb for nb in adj[grid[0][c - 1]]
            if nb not in placed and len(adj[nb]) == expected_deg
        ]
        grid[0][c] = candidates[0]
        placed.add(candidates[0])

    for r in range(1, n):
        for c in range(n):
            candidates = list(adj[grid[r - 1][c]] - placed)
            node = candidates[0]
            grid[r][c] = node
            placed.add(node)

    return grid


def format_grid(grid: list[list[str]]) -> str:
    if not grid:
        return ""
    width = max(len(cell) for row in grid for cell in row)
    col_width = width + 2
    n = len(grid)
    vert_line = ("|" + " " * (col_width - 1)) * (n - 1) + "|"

    lines = []
    for r, row in enumerate(grid):
        row_str = "".join(cell.ljust(col_width, "-") for cell in row[:-1]) + row[-1]
        lines.append(row_str)
        if r < n - 1:
            lines.append(vert_line)
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--example")
    args = parser.parse_args()
    filename = "input.txt"
    if args.example:
        filename = f"example{args.example}.txt"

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

    grid = build_grid(edges)
    print(format_grid(grid))
    if grid and len(grid) % 2 == 1:
        mid = len(grid) // 2
        print(f"\nMiddle: {grid[mid][mid]}")

    return 0


if __name__ == '__main__':
    raise SystemExit(main())
