import argparse
from collections.abc import Callable


def _make_command(is_add: bool, x: int, cmp_op: str | None, y: int) -> Callable[[int], int]:
    def command(acc: int) -> int:
        if cmp_op == "<" and not (acc < y):
            return acc
        if cmp_op == ">" and not (acc > y):
            return acc
        return acc + x if is_add else x - acc

    return command


def _get_commands(program_input: list[str]) -> list[Callable[[int], int]]:
    commands: list[Callable[[int], int]] = []
    for line in program_input:
        if not line:
            continue
        parts = line.split(" if ")
        expr = parts[0].split()
        is_add = expr[3] == "+"
        x = int(expr[4]) if is_add else int(expr[2])
        if len(parts) == 2:
            cond = parts[1].split()
            cmp_op = cond[1]
            y = int(cond[2])
        else:
            cmp_op = None
            y = 0
        commands.append(_make_command(is_add, x, cmp_op, y))
    return commands

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--example")
    args = parser.parse_args()
    filename = "input.txt"
    if args.example:
        filename = f"example{args.example}.txt"

    with open(filename, "r") as file:
        program_input = [line.strip() for line in file]

    commands = _get_commands(program_input)
    value = 2026
    for command in commands:
        value = command(value)


    print(value)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
