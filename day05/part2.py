import argparse
from pathlib import Path
from typing import Callable


def _get_command(cmd: str) -> Callable[[int], int]:
    inner = cmd[1:-1]

    if inner == "oct":
        return lambda x: int(f"{x:o}")
    elif inner == "bksp":
        return lambda x: x // 10
    elif inner.startswith("*"):
        factor = int(inner[1:])
        return lambda x: x * factor
    elif inner.startswith("/"):
        factor = int(inner[1:])
        return lambda x: x // factor
    elif "->" in inner:
        inp, out = inner.split("->", 1)
        return lambda x: int(str(x).replace(inp, out))
    else:
        return lambda x: int(f"{x}{inner}")


def solve(commands: list[Callable[[int], int]]) -> int:
    reachable = {0}
    frontier = {0}
    while True:
        next_frontier = set()
        for val in frontier:
            for cmd in commands:
                next_val = cmd(val)
                if next_val >= 10000:
                    continue
                if next_val not in reachable:
                    next_frontier.add(next_val)
        reachable.update(next_frontier)
        frontier = next_frontier
        if len(frontier) == 0:
            break
    return sum(reachable)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--example")
    args = parser.parse_args()
    filename = "input.txt"
    if args.example:
        filename = f"example{args.example}.txt"

    filepath = Path(__file__).parent / filename
    with open(filepath, "r") as file:
        program_input = [_get_command(cmd) for cmd in file.read().split()]

    print(solve(program_input))

    return 0


if __name__ == '__main__':
    raise SystemExit(main())
