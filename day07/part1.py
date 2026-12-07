import argparse
from fractions import Fraction


def parse_rules(lines: list[str]) -> dict[str, tuple]:
    rules: dict[str, tuple] = {}
    for line in lines:
        parts = line.split()
        name = parts[0]
        if parts[2] == "at":
            x, y = map(int, parts[3].split(","))
            rules[name] = ("at", x, y)
        elif parts[2] == "between":
            rules[name] = ("between", parts[3], parts[5])
        else:
            dx, dy = map(int, parts[2].split(","))
            rules[name] = ("from", dx, dy, parts[4])
    return rules


def resolve(target: str, rules: dict[str, tuple]) -> tuple[Fraction, Fraction]:
    coords: dict[str, tuple[Fraction, Fraction]] = {}
    stack = [target]
    while stack:
        name = stack[-1]
        if name in coords:
            stack.pop()
            continue
        rule = rules[name]
        if rule[0] == "at":
            coords[name] = (Fraction(rule[1]), Fraction(rule[2]))
            stack.pop()
        elif rule[0] == "from":
            _, dx, dy, src = rule
            if src in coords:
                x, y = coords[src]
                coords[name] = (x + dx, y + dy)
                stack.pop()
            else:
                stack.append(src)
        else:
            _, a, b = rule
            if a in coords and b in coords:
                x1, y1 = coords[a]
                x2, y2 = coords[b]
                coords[name] = ((x1 + x2) / 2, (y1 + y2) / 2)
                stack.pop()
            else:
                if a not in coords:
                    stack.append(a)
                if b not in coords:
                    stack.append(b)
    return coords[target]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--example")
    args = parser.parse_args()
    filename = "input.txt"
    if args.example:
        filename = f"example{args.example}.txt"

    with open(filename, "r") as file:
        program_input = [line.strip() for line in file if line.strip()]

    rules = parse_rules(program_input)
    x, y = resolve("SHOVEL", rules)
    print(f"{x},{y}")

    return 0


if __name__ == '__main__':
    raise SystemExit(main())
