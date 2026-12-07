import argparse
import collections
from fractions import Fraction


def parse_constraints(lines: list[str]) -> list[tuple]:
    constraints: list[tuple] = []
    for line in lines:
        parts = line.split()
        name = parts[0]
        if parts[2] == "at":
            x, y = map(int, parts[3].split(","))
            constraints.append(("at", name, x, y))
        elif parts[2] == "between":
            constraints.append(("between", name, parts[3], parts[5]))
        else:
            dx, dy = map(int, parts[2].split(","))
            constraints.append(("from", name, dx, dy, parts[4]))
    return constraints


def solve_linear_component(
    target: str,
    constraints: list[tuple],
    coords: dict[str, tuple[Fraction, Fraction]],
) -> tuple[Fraction, Fraction]:
    unknown_to_cidxs: dict[str, list[int]] = collections.defaultdict(list)
    for idx, c in enumerate(constraints):
        if c[0] == "from":
            names = (c[1], c[4])
        elif c[0] == "between":
            names = (c[1], c[2], c[3])
        else:
            continue
        for name in names:
            if name not in coords:
                unknown_to_cidxs[name].append(idx)

    comp_nodes: list[str] = []
    seen_nodes: set[str] = {target}
    comp_cidxs: set[int] = set()
    q = collections.deque([target])
    while q:
        u = q.popleft()
        comp_nodes.append(u)
        for idx in unknown_to_cidxs[u]:
            if idx in comp_cidxs:
                continue
            comp_cidxs.add(idx)
            c = constraints[idx]
            names = (c[1], c[4]) if c[0] == "from" else (c[1], c[2], c[3])
            for v in names:
                if v not in coords and v not in seen_nodes:
                    seen_nodes.add(v)
                    q.append(v)

    col = {name: i for i, name in enumerate(comp_nodes)}
    m = len(comp_nodes)
    rows: list[list[Fraction]] = []
    for idx in comp_cidxs:
        c = constraints[idx]
        row = [Fraction(0)] * (m + 2)
        if c[0] == "from":
            _, y, dx, dy, x = c
            rx, ry = Fraction(dx), Fraction(dy)
            terms = ((y, 1), (x, -1))
        else:
            _, z, a, b = c
            rx, ry = Fraction(0), Fraction(0)
            terms = ((z, 2), (a, -1), (b, -1))
        for var, coeff in terms:
            if var in coords:
                rx -= coeff * coords[var][0]
                ry -= coeff * coords[var][1]
            else:
                row[col[var]] += coeff
        row[m] = rx
        row[m + 1] = ry
        rows.append(row)

    pivot_row = 0
    pivot_cols: dict[int, int] = {}
    for c_idx in range(m):
        p = next((r for r in range(pivot_row, len(rows)) if rows[r][c_idx] != 0), None)
        if p is None:
            continue
        rows[pivot_row], rows[p] = rows[p], rows[pivot_row]
        scale = rows[pivot_row][c_idx]
        rows[pivot_row] = [v / scale for v in rows[pivot_row]]
        for r in range(len(rows)):
            if r != pivot_row and rows[r][c_idx] != 0:
                factor = rows[r][c_idx]
                rows[r] = [rv - factor * pv for rv, pv in zip(rows[r], rows[pivot_row])]
        pivot_cols[c_idx] = pivot_row
        pivot_row += 1

    r = pivot_cols[col[target]]
    return rows[r][m], rows[r][m + 1]


def resolve(target: str, constraints: list[tuple]) -> tuple[Fraction, Fraction]:
    coords: dict[str, tuple[Fraction, Fraction]] = {}
    node_to_cidxs: dict[str, list[int]] = collections.defaultdict(list)
    queue: collections.deque[str] = collections.deque()

    for idx, c in enumerate(constraints):
        if c[0] == "at":
            _, name, x, y = c
            if name not in coords:
                coords[name] = (Fraction(x), Fraction(y))
                queue.append(name)
        elif c[0] == "from":
            node_to_cidxs[c[1]].append(idx)
            node_to_cidxs[c[4]].append(idx)
        else:
            node_to_cidxs[c[1]].append(idx)
            node_to_cidxs[c[2]].append(idx)
            node_to_cidxs[c[3]].append(idx)

    while queue and target not in coords:
        node = queue.popleft()
        for idx in node_to_cidxs[node]:
            c = constraints[idx]
            if c[0] == "from":
                _, y, dx, dy, x = c
                if x in coords and y not in coords:
                    coords[y] = (coords[x][0] + dx, coords[x][1] + dy)
                    queue.append(y)
                elif y in coords and x not in coords:
                    coords[x] = (coords[y][0] - dx, coords[y][1] - dy)
                    queue.append(x)
            else:
                _, z, a, b = c
                if a in coords and b in coords and z not in coords:
                    coords[z] = ((coords[a][0] + coords[b][0]) / 2, (coords[a][1] + coords[b][1]) / 2)
                    queue.append(z)
                elif z in coords and a in coords and b not in coords:
                    coords[b] = (2 * coords[z][0] - coords[a][0], 2 * coords[z][1] - coords[a][1])
                    queue.append(b)
                elif z in coords and b in coords and a not in coords:
                    coords[a] = (2 * coords[z][0] - coords[b][0], 2 * coords[z][1] - coords[b][1])
                    queue.append(a)

    if target in coords:
        return coords[target]

    return solve_linear_component(target, constraints, coords)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--example")
    args = parser.parse_args()
    filename = "input.txt"
    if args.example:
        filename = f"example{args.example}.txt"

    with open(filename, "r") as file:
        program_input = [line.strip() for line in file if line.strip()]

    constraints = parse_constraints(program_input)
    x, y = resolve("X", constraints)
    print(f"{x},{y}")

    return 0


if __name__ == '__main__':
    raise SystemExit(main())
