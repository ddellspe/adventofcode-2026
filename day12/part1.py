import argparse
import heapq
from collections import defaultdict, deque

Port = tuple[str, int]
Node = tuple[int, int, str, int]
DIRS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def _parse_rooms(lines: list[str]) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    groups: list[list[str]] = []
    cur: list[str] = []
    for line in lines:
        if line:
            cur.append(line)
        elif cur:
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)

    recursive: dict[str, list[str]] = {}
    mundane: dict[str, list[str]] = {}
    for i in range(0, len(groups), 3):
        name = groups[i][0].split('"')[1]
        recursive[name] = groups[i + 1]
        mundane[name] = groups[i + 2]
    return recursive, mundane


def _mundane_dists(grid: list[str]) -> dict[Port, dict[Port, int]]:
    m = len(grid)
    pos_to_port: dict[tuple[int, int], Port] = {}
    for i in range(m):
        if grid[0][i] == ".":
            pos_to_port[(0, i)] = ("N", i)
        if grid[m - 1][i] == ".":
            pos_to_port[(m - 1, i)] = ("S", i)
        if grid[i][0] == ".":
            pos_to_port[(i, 0)] = ("W", i)
        if grid[i][m - 1] == ".":
            pos_to_port[(i, m - 1)] = ("E", i)

    dists: dict[Port, dict[Port, int]] = {}
    for start_pos, start_port in pos_to_port.items():
        seen = {start_pos: 0}
        q = deque([start_pos])
        while q:
            r, c = q.popleft()
            nd = seen[(r, c)] + 1
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < m and 0 <= nc < m and grid[nr][nc] == "." and (nr, nc) not in seen:
                    seen[(nr, nc)] = nd
                    q.append((nr, nc))
        targets = {
            end_port: seen[end_pos]
            for end_pos, end_port in pos_to_port.items()
            if end_pos != start_pos and end_pos in seen
        }
        if targets:
            dists[start_port] = targets
    return dists


def _expand_level(
    recursive: dict[str, list[str]],
    dists: dict[str, dict[Port, dict[Port, int]]],
    side_len: int,
) -> dict[str, dict[Port, dict[Port, int]]]:
    side_ports: dict[str, dict[str, set[int]]] = {}
    for name, room_dists in dists.items():
        by_side: dict[str, set[int]] = {"N": set(), "S": set(), "W": set(), "E": set()}
        for side, coord in room_dists:
            by_side[side].add(coord)
        side_ports[name] = by_side

    next_dists: dict[str, dict[Port, dict[Port, int]]] = {}

    for name, grid in recursive.items():
        s = len(grid)
        adj: dict[Node, list[tuple[Node, int]]] = defaultdict(list)

        for r in range(s):
            for c in range(s):
                sub = grid[r][c]
                for (s1, c1), targets in dists[sub].items():
                    u = (r, c, s1, c1)
                    adj_u = adj[u]
                    for (s2, c2), w in targets.items():
                        adj_u.append(((r, c, s2, c2), w))

        for r in range(s):
            for c in range(s - 1):
                for coord in side_ports[grid[r][c]]["E"] & side_ports[grid[r][c + 1]]["W"]:
                    u = (r, c, "E", coord)
                    v = (r, c + 1, "W", coord)
                    adj[u].append((v, 1))
                    adj[v].append((u, 1))

        for r in range(s - 1):
            for c in range(s):
                for coord in side_ports[grid[r][c]]["S"] & side_ports[grid[r + 1][c]]["N"]:
                    u = (r, c, "S", coord)
                    v = (r + 1, c, "N", coord)
                    adj[u].append((v, 1))
                    adj[v].append((u, 1))

        outer: dict[Node, Port] = {}
        for c in range(s):
            for coord in side_ports[grid[0][c]]["N"]:
                outer[(0, c, "N", coord)] = ("N", c * side_len + coord)
            for coord in side_ports[grid[s - 1][c]]["S"]:
                outer[(s - 1, c, "S", coord)] = ("S", c * side_len + coord)
        for r in range(s):
            for coord in side_ports[grid[r][0]]["W"]:
                outer[(r, 0, "W", coord)] = ("W", r * side_len + coord)
            for coord in side_ports[grid[r][s - 1]]["E"]:
                outer[(r, s - 1, "E", coord)] = ("E", r * side_len + coord)

        room_dists: dict[Port, dict[Port, int]] = {}
        for start_node, start_port in outer.items():
            best = {start_node: 0}
            heap: list[tuple[int, Node]] = [(0, start_node)]
            while heap:
                d, u = heapq.heappop(heap)
                if d > best[u]:
                    continue
                for v, w in adj[u]:
                    nd = d + w
                    if v not in best or nd < best[v]:
                        best[v] = nd
                        heapq.heappush(heap, (nd, v))
            targets = {
                end_port: best[end_node]
                for end_node, end_port in outer.items()
                if end_node != start_node and end_node in best
            }
            if targets:
                room_dists[start_port] = targets
        next_dists[name] = room_dists

    return next_dists


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--example")
    args = parser.parse_args()
    filename = "input.txt"
    if args.example:
        filename = f"example{args.example}.txt"

    with open(filename, "r") as file:
        program_input = [line.strip() for line in file]

    recursive, mundane = _parse_rooms(program_input)
    dists = {name: _mundane_dists(grid) for name, grid in mundane.items()}
    side_len = len(mundane["T"])
    rec_size = len(recursive["T"])

    for _ in range(9):
        dists = _expand_level(recursive, dists, side_len)
        side_len *= rec_size

    answer = min(
        dist
        for (s1, _), targets in dists["T"].items()
        if s1 == "W"
        for (s2, _), dist in targets.items()
        if s2 == "E"
    )
    print(answer)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
