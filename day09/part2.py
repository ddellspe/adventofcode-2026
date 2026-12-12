import argparse
from collections import deque

TILE_DIRS = {
    "|": frozenset({"N", "S"}),
    "-": frozenset({"W", "E"}),
    "F": frozenset({"S", "E"}),
    "7": frozenset({"S", "W"}),
    "L": frozenset({"N", "E"}),
    "J": frozenset({"N", "W"}),
}
DIRS_TO_TILE = {dirs: tile for tile, dirs in TILE_DIRS.items()}
NEIGHBORS = (
    ("N", -1, 0),
    ("S", 1, 0),
    ("W", 0, -1),
    ("E", 0, 1),
)


def _process_puzzle(puzzle_input: dict[tuple[int, int], str]) -> dict[tuple[int, int], str]:
    cells = [pos for pos, val in puzzle_input.items() if val != "#"]
    n = len(cells)
    pos_to_id = {pos: i for i, pos in enumerate(cells)}

    cell_edges: list[list[tuple[int, int]]] = [[] for _ in range(n)]
    cell_edges_dir: list[list[tuple[int, int, str]]] = [[] for _ in range(n)]
    edge_u: list[int] = []
    edge_v: list[int] = []

    for u, (row, col) in enumerate(cells):
        for direction, dr, dc in NEIGHBORS:
            npos = (row + dr, col + dc)
            if npos in pos_to_id:
                v = pos_to_id[npos]
                if u < v:
                    e = len(edge_u)
                    edge_u.append(u)
                    edge_v.append(v)
                    opp = {"N": "S", "S": "N", "W": "E", "E": "W"}[direction]
                    cell_edges[u].append((e, v))
                    cell_edges[v].append((e, u))
                    cell_edges_dir[u].append((e, v, direction))
                    cell_edges_dir[v].append((e, u, opp))

    num_edges = len(edge_u)
    edge_state = [0] * num_edges
    true_deg = [0] * n
    false_deg = [4 - len(cell_edges[u]) for u in range(n)]
    other_end = list(range(n))
    comp_len = [1] * n

    edge_trail: list[int] = []
    path_trail: list[tuple[int, int, int, int, int, int]] = []

    def undo(edge_mark: int, path_mark: int) -> None:
        while len(path_trail) > path_mark:
            a, old_oa, old_la, b, old_ob, old_lb = path_trail.pop()
            other_end[a] = old_oa
            comp_len[a] = old_la
            other_end[b] = old_ob
            comp_len[b] = old_lb
        while len(edge_trail) > edge_mark:
            e = edge_trail.pop()
            val = edge_state[e]
            edge_state[e] = 0
            u = edge_u[e]
            v = edge_v[e]
            if val == 1:
                true_deg[u] -= 1
                true_deg[v] -= 1
            else:
                false_deg[u] -= 1
                false_deg[v] -= 1

    def propagate(pending: deque[tuple[int, int]]) -> bool:
        while pending:
            e, val = pending.popleft()
            cur = edge_state[e]
            if cur == val:
                continue
            if cur != 0:
                return False

            edge_state[e] = val
            edge_trail.append(e)
            u = edge_u[e]
            v = edge_v[e]

            if val == 1:
                true_deg[u] += 1
                true_deg[v] += 1
                if true_deg[u] > 2 or true_deg[v] > 2:
                    return False

                if other_end[u] == v:
                    if comp_len[u] < n:
                        return False
                else:
                    a = other_end[u]
                    b = other_end[v]
                    new_len = comp_len[u] + comp_len[v]
                    path_trail.append((a, other_end[a], comp_len[a], b, other_end[b], comp_len[b]))
                    other_end[a] = b
                    other_end[b] = a
                    comp_len[a] = new_len
                    comp_len[b] = new_len

                    if new_len < n:
                        for adj_e, nb in cell_edges[a]:
                            if nb == b:
                                if edge_state[adj_e] == 0:
                                    pending.append((adj_e, -1))
                                break
                    else:
                        for adj_e, nb in cell_edges[a]:
                            if nb == b:
                                if edge_state[adj_e] == 0:
                                    pending.append((adj_e, 1))
                                elif edge_state[adj_e] == -1:
                                    return False
                                break
                        else:
                            return False

                if true_deg[u] == 2:
                    for adj_e, _ in cell_edges[u]:
                        if edge_state[adj_e] == 0:
                            pending.append((adj_e, -1))
                if true_deg[v] == 2:
                    for adj_e, _ in cell_edges[v]:
                        if edge_state[adj_e] == 0:
                            pending.append((adj_e, -1))
            else:
                false_deg[u] += 1
                false_deg[v] += 1
                if false_deg[u] > 2 or false_deg[v] > 2:
                    return False

                if false_deg[u] == 2:
                    for adj_e, _ in cell_edges[u]:
                        if edge_state[adj_e] == 0:
                            pending.append((adj_e, 1))
                if false_deg[v] == 2:
                    for adj_e, _ in cell_edges[v]:
                        if edge_state[adj_e] == 0:
                            pending.append((adj_e, 1))

        return True

    pending: deque[tuple[int, int]] = deque()
    for u, pos in enumerate(cells):
        ch = puzzle_input[pos]
        if ch != ".":
            dirs = TILE_DIRS[ch]
            for e, _, direction in cell_edges_dir[u]:
                pending.append((e, 1 if direction in dirs else -1))
        elif false_deg[u] == 2:
            for e, _ in cell_edges[u]:
                pending.append((e, 1))

    propagate(pending)

    stack: list[tuple[int, int, int, int, int]] = []
    start_u = 0

    while True:
        while start_u < n and true_deg[start_u] == 2:
            start_u += 1
        if start_u == n:
            break

        best_u = start_u
        best_score = true_deg[start_u] + false_deg[start_u]
        if best_score < 2:
            for u in range(start_u + 1, n):
                if true_deg[u] < 2:
                    score = true_deg[u] + false_deg[u]
                    if score > best_score:
                        best_score = score
                        best_u = u
                        if score == 2:
                            break

        branch_e = next(e for e, _ in cell_edges[best_u] if edge_state[e] == 0)
        edge_mark = len(edge_trail)
        path_mark = len(path_trail)
        if propagate(deque([(branch_e, 1)])):
            stack.append((branch_e, 1, edge_mark, path_mark, start_u))
            continue

        undo(edge_mark, path_mark)
        if propagate(deque([(branch_e, -1)])):
            stack.append((branch_e, -1, edge_mark, path_mark, start_u))
            continue

        undo(edge_mark, path_mark)
        while stack:
            prev_e, prev_val, prev_em, prev_pm, prev_start = stack.pop()
            undo(prev_em, prev_pm)
            if prev_val == 1:
                if propagate(deque([(prev_e, -1)])):
                    stack.append((prev_e, -1, prev_em, prev_pm, prev_start))
                    start_u = prev_start
                    break
                undo(prev_em, prev_pm)

    result = dict(puzzle_input)
    for u, pos in enumerate(cells):
        dirs = frozenset(direction for e, _, direction in cell_edges_dir[u] if edge_state[e] == 1)
        result[pos] = DIRS_TO_TILE[dirs]
    return result

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--example")
    args = parser.parse_args()
    filename = "input.txt"
    if args.example:
        filename = f"example{args.example}.txt"

    with open(filename, "r") as file:
        program_input = [line.strip() for line in file if line.strip()]

    puzzle_input: dict[tuple[int, int], str] = {}

    for row, line in enumerate(program_input):
        for col, val in enumerate(line):
            puzzle_input[(row, col)] = val

    final_puzzle = _process_puzzle(puzzle_input=puzzle_input)
    total_score = 0
    for (row, col), trace_type in final_puzzle.items():
        score = 2 if trace_type == "|" else 3 if trace_type == "-" else 5 if trace_type == "F" else 7 if trace_type == "7" else 11 if trace_type == "L" else 13 if trace_type == "J" else 0
        score_factor = 1 + row + col * 1000
        total_score += score * score_factor

    print(total_score)

    return 0


if __name__ == '__main__':
    raise SystemExit(main())
