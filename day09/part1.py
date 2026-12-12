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
ALL_DIRS = frozenset({"N", "S", "W", "E"})
NEIGHBORS = (
    ("N", -1, 0, "S"),
    ("S", 1, 0, "N"),
    ("W", 0, -1, "E"),
    ("E", 0, 1, "W"),
)


def _process_puzzle(puzzle_input: dict[tuple[int, int], str]) -> dict[tuple[int, int], str]:
    grid = dict(puzzle_input)
    queue = deque(pos for pos, val in grid.items() if val == ".")

    while queue:
        row, col = queue.popleft()
        if grid[(row, col)] != ".":
            continue

        connected = set()
        blocked = set()
        for direction, dr, dc, opposite in NEIGHBORS:
            neighbor = grid.get((row + dr, col + dc))
            if neighbor is None or neighbor == "#":
                blocked.add(direction)
            elif neighbor != ".":
                if opposite in TILE_DIRS[neighbor]:
                    connected.add(direction)
                else:
                    blocked.add(direction)

        if len(connected) == 2:
            grid[(row, col)] = DIRS_TO_TILE[frozenset(connected)]
        elif len(blocked) == 2:
            grid[(row, col)] = DIRS_TO_TILE[ALL_DIRS - blocked]
        else:
            continue

        for _, dr, dc, _ in NEIGHBORS:
            npos = (row + dr, col + dc)
            if grid.get(npos) == ".":
                queue.append(npos)

    return grid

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
