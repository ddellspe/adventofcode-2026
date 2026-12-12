import argparse
import heapq
from collections import deque

DIRS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def _score_map(map: str) -> int:
    grid = map.splitlines()
    rows = len(grid)
    cols = len(grid[0])
    visited = [[False] * cols for _ in range(rows)]

    robot_cells: list[list[tuple[int, int]]] = []
    robot_fwd: list[list[list[int]]] = []
    robot_rev: list[list[list[list[int]]]] = []
    robot_single_dist: list[list[int]] = []
    robot_shelters: list[list[int]] = []
    robot_is_solo: list[bool] = []
    start_positions: list[int] = []
    multi_groups: list[list[int]] = []

    for r in range(rows):
        for c in range(cols):
            if visited[r][c] or grid[r][c] == "#":
                continue
            visited[r][c] = True
            q = deque([(r, c)])
            cells: list[tuple[int, int]] = []
            robots_pos: list[tuple[int, int]] = []
            shelters_pos: list[tuple[int, int]] = []

            while q:
                cr, cc = q.popleft()
                cells.append((cr, cc))
                ch = grid[cr][cc]
                if ch == "@":
                    robots_pos.append((cr, cc))
                elif ch == "S":
                    shelters_pos.append((cr, cc))
                for dr, dc in DIRS:
                    nr, nc = cr + dr, cc + dc
                    if 0 <= nr < rows and 0 <= nc < cols and not visited[nr][nc] and grid[nr][nc] != "#":
                        visited[nr][nc] = True
                        q.append((nr, nc))

            if not robots_pos:
                continue

            v_count = len(cells)
            pos_to_id = {pos: idx for idx, pos in enumerate(cells)}
            fwd = [[0] * v_count for _ in range(4)]
            for u, (cr, cc) in enumerate(cells):
                for d, (dr, dc) in enumerate(DIRS):
                    nxt = (cr + dr, cc + dc)
                    fwd[d][u] = pos_to_id.get(nxt, u)

            shelter_ids = [pos_to_id[pos] for pos in shelters_pos]
            single_dist = [-1] * v_count
            sq: deque[int] = deque()
            for sid in shelter_ids:
                single_dist[sid] = 0
                sq.append(sid)
            while sq:
                u = sq.popleft()
                nd = single_dist[u] + 1
                for d in range(4):
                    v = fwd[d][u]
                    if single_dist[v] == -1:
                        single_dist[v] = nd
                        sq.append(v)

            is_solo = len(robots_pos) == 1
            if is_solo:
                rev: list[list[list[int]]] = [[[] for _ in range(v_count)] for _ in range(4)]
                for d in range(4):
                    for u in range(v_count):
                        rev[d][fwd[d][u]].append(u)
            else:
                rev = []

            group_robot_ids: list[int] = []
            robot_ids_sorted = sorted(pos_to_id[pos] for pos in robots_pos)
            for rid in robot_ids_sorted:
                group_robot_ids.append(len(start_positions))
                start_positions.append(rid)
                robot_cells.append(cells)
                robot_fwd.append(fwd)
                robot_rev.append(rev)
                robot_single_dist.append(single_dist)
                robot_shelters.append(shelter_ids)
                robot_is_solo.append(is_solo)

            if not is_solo:
                multi_groups.append(group_robot_ids)

    k = len(start_positions)
    start = tuple(start_positions)
    if k == 1:
        return robot_single_dist[0][start[0]]

    pair_tables: list[tuple[int, int, int, list[int]]] = []
    solo_ids = [i for i in range(k) if robot_is_solo[i]]
    for a_idx in range(len(solo_ids)):
        i = solo_ids[a_idx]
        vi = len(robot_cells[i])
        rev_i = robot_rev[i]
        shelters_i = robot_shelters[i]
        for b_idx in range(a_idx + 1, len(solo_ids)):
            j = solo_ids[b_idx]
            vj = len(robot_cells[j])
            if vi * vj > 50000:
                continue
            rev_j = robot_rev[j]
            shelters_j = robot_shelters[j]
            pdist = [-1] * (vi * vj)
            pq: deque[tuple[int, int]] = deque()
            for si in shelters_i:
                base = si * vj
                for sj in shelters_j:
                    pdist[base + sj] = 0
                    pq.append((si, sj))
            while pq:
                ci, cj = pq.popleft()
                nd = pdist[ci * vj + cj] + 1
                for d in range(4):
                    rj_list = rev_j[d][cj]
                    for ui in rev_i[d][ci]:
                        base = ui * vj
                        for uj in rj_list:
                            idx = base + uj
                            if pdist[idx] == -1:
                                pdist[idx] = nd
                                pq.append((ui, uj))
            pair_tables.append((i, j, vj, pdist))

    if k == 2 and len(pair_tables) == 1:
        i, j, vj, pdist = pair_tables[0]
        return pdist[start[i] * vj + start[j]]

    def heuristic(state: tuple[int, ...]) -> int:
        h = 0
        for i in range(k):
            d_i = robot_single_dist[i][state[i]]
            if d_i > h:
                h = d_i
        for i, j, vj, pdist in pair_tables:
            d_ij = pdist[state[i] * vj + state[j]]
            if d_ij == -1:
                return -1
            if d_ij > h:
                h = d_ij
        return h

    def step(state: tuple[int, ...], d: int) -> tuple[int, ...]:
        if not multi_groups:
            return tuple(robot_fwd[i][d][state[i]] for i in range(k))
        nxt = [robot_fwd[i][d][state[i]] if robot_is_solo[i] else 0 for i in range(k)]
        dr, dc = DIRS[d]
        for group in multi_groups:
            cells = robot_cells[group[0]]
            fwd = robot_fwd[group[0]][d]
            order = sorted(group, key=lambda idx: -(dr * cells[state[idx]][0] + dc * cells[state[idx]][1]))
            next_occ: set[int] = set()
            moved: list[int] = []
            for idx in order:
                cand = fwd[state[idx]]
                if cand not in next_occ:
                    next_occ.add(cand)
                    moved.append(cand)
                else:
                    next_occ.add(state[idx])
                    moved.append(state[idx])
            moved.sort()
            for idx, pos in zip(group, moved):
                nxt[idx] = pos
        return tuple(nxt)

    start_h = heuristic(start)
    if start_h == 0:
        return 0

    inf = 10**18
    heap: list[tuple[int, int, tuple[int, ...]]] = [(start_h, start_h, start)]
    best_g: dict[tuple[int, ...], int] = {start: 0}

    while heap:
        f, h, state = heapq.heappop(heap)
        if h == 0:
            return f
        cur_g = f - h
        if cur_g > best_g[state]:
            continue
        nxt_g = cur_g + 1
        for d in range(4):
            nxt = step(state, d)
            if nxt == state:
                continue
            if nxt_g < best_g.get(nxt, inf):
                nxt_h = heuristic(nxt)
                if nxt_h == -1:
                    continue
                best_g[nxt] = nxt_g
                heapq.heappush(heap, (nxt_g + nxt_h, nxt_h, nxt))

    return 0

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
