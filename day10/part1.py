import argparse
from collections import deque

DIRS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def _min_matching(cost: list[list[int]]) -> int:
    k = len(cost)
    m = len(cost[0])
    inf = 10**18
    u = [0] * (k + 1)
    v = [0] * (m + 1)
    p = [0] * (m + 1)
    way = [0] * (m + 1)

    for i in range(1, k + 1):
        p[0] = i
        j0 = 0
        minv = [inf] * (m + 1)
        used = [False] * (m + 1)
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = inf
            j1 = 0
            row = cost[i0 - 1]
            for j in range(1, m + 1):
                if not used[j]:
                    cur = row[j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j
            for j in range(m + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break

    return -v[0]


def _score_map(map: str) -> int:
    grid = map.splitlines()
    rows = len(grid)
    cols = len(grid[0])
    visited = [[False] * cols for _ in range(rows)]
    total = 0

    for r in range(rows):
        for c in range(cols):
            if visited[r][c] or grid[r][c] == "#":
                continue
            visited[r][c] = True
            comp_queue = deque([(r, c)])
            robots: list[tuple[int, int]] = []
            shelters: list[tuple[int, int]] = []

            while comp_queue:
                cr, cc = comp_queue.popleft()
                ch = grid[cr][cc]
                if ch == "@":
                    robots.append((cr, cc))
                elif ch == "S":
                    shelters.append((cr, cc))
                for dr, dc in DIRS:
                    nr, nc = cr + dr, cc + dc
                    if 0 <= nr < rows and 0 <= nc < cols and not visited[nr][nc] and grid[nr][nc] != "#":
                        visited[nr][nc] = True
                        comp_queue.append((nr, nc))

            if not robots:
                continue

            if len(robots) == 1:
                sr, sc = robots[0]
                seen = {(sr, sc)}
                q = deque([(sr, sc, 0)])
                while q:
                    cr, cc, dist = q.popleft()
                    if grid[cr][cc] == "S":
                        total += dist
                        break
                    for dr, dc in DIRS:
                        nr, nc = cr + dr, cc + dc
                        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in seen:
                            seen.add((nr, nc))
                            q.append((nr, nc, dist + 1))
            else:
                shelter_idx = {pos: idx for idx, pos in enumerate(shelters)}
                num_shelters = len(shelters)
                cost: list[list[int]] = []
                for sr, sc in robots:
                    row_dist = [0] * num_shelters
                    found = 0
                    seen = {(sr, sc)}
                    q = deque([(sr, sc, 0)])
                    while q:
                        cr, cc, dist = q.popleft()
                        if (cr, cc) in shelter_idx:
                            row_dist[shelter_idx[(cr, cc)]] = dist
                            found += 1
                            if found == num_shelters:
                                break
                        for dr, dc in DIRS:
                            nr, nc = cr + dr, cc + dc
                            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in seen:
                                seen.add((nr, nc))
                                q.append((nr, nc, dist + 1))
                    cost.append(row_dist)
                total += _min_matching(cost)

    return total

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--example")
    args = parser.parse_args()
    filename = "input.txt"
    if args.example:
        filename = f"example{args.example}.txt"

    with open(filename, "r") as file:
        program_input = "\n".join([line.strip() for line in file])

    score = 1
    for map in program_input.split("\n\n"):
        score *= _score_map(map)

    print(score)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
