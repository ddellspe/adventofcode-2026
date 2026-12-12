import argparse
from collections import defaultdict


def _get_commands(program_input: list[str]) -> list[tuple[bool, int, str | None, int]]:
    commands: list[tuple[bool, int, str | None, int]] = []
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
        commands.append((is_add, x, cmp_op, y))
    return commands


def _transform(
    lo: int | None, hi: int | None, mult: int, is_add: bool, x: int
) -> tuple[int | None, int | None, int]:
    if is_add:
        return (None if lo is None else lo + x, None if hi is None else hi + x, mult)
    return (None if hi is None else x - hi, None if lo is None else x - lo, mult)


def _merge(pieces: list[tuple[int | None, int | None, int]]) -> list[tuple[int | None, int | None, int]]:
    base_mult = 0
    events: dict[int, int] = defaultdict(int)
    for lo, hi, mult in pieces:
        if lo is None:
            base_mult += mult
        else:
            events[lo] += mult
        if hi is not None:
            events[hi + 1] -= mult

    merged: list[tuple[int | None, int | None, int]] = []
    cur_mult = base_mult
    prev_pos: int | None = None
    for pos in sorted(events):
        delta = events[pos]
        if delta == 0:
            continue
        if cur_mult > 0:
            merged.append((prev_pos, pos - 1, cur_mult))
        cur_mult += delta
        prev_pos = pos

    if cur_mult > 0:
        merged.append((prev_pos, None, cur_mult))
    return merged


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
    intervals: list[tuple[int | None, int | None, int]] = [(None, None, 1)]

    for is_add, x, cmp_op, y in commands:
        if cmp_op is None:
            if is_add:
                intervals = [_transform(lo, hi, mult, True, x) for lo, hi, mult in intervals]
            else:
                intervals = [_transform(lo, hi, mult, False, x) for lo, hi, mult in reversed(intervals)]
            continue

        pieces: list[tuple[int | None, int | None, int]] = []
        if cmp_op == "<":
            for lo, hi, mult in intervals:
                if lo is None or lo <= y - 1:
                    hi_t = y - 1 if (hi is None or hi > y - 1) else hi
                    pieces.append(_transform(lo, hi_t, mult, is_add, x))
                if hi is None or hi >= y:
                    lo_n = y if (lo is None or lo < y) else lo
                    pieces.append((lo_n, hi, mult))
        else:
            for lo, hi, mult in intervals:
                if lo is None or lo <= y:
                    hi_n = y if (hi is None or hi > y) else hi
                    pieces.append((lo, hi_n, mult))
                if hi is None or hi >= y + 1:
                    lo_t = y + 1 if (lo is None or lo < y + 1) else lo
                    pieces.append(_transform(lo_t, hi, mult, is_add, x))
        intervals = _merge(pieces)

    target = 2026
    count = 0
    for lo, hi, mult in intervals:
        if (lo is None or lo <= target) and (hi is None or target <= hi):
            count = mult
            break

    print(count)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
