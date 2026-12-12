import argparse
import math


def char_at(seed: str, pos: int) -> str:
    seed_len = len(seed)
    while pos >= seed_len:
        d = pos - seed_len
        k = (math.isqrt(8 * d + 1) + 1) // 2
        offset = d - k * (k - 1) // 2
        pos = 2 * k - 2 - offset
    return seed[pos]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--example")
    args = parser.parse_args()
    filename = "input.txt"
    if args.example:
        filename = f"example{args.example}.txt"

    with open(filename, "r") as file:
        program_input = [line.strip() for line in file if line.strip()]

    seed = program_input[0].split(":")[1].strip()
    start = int(program_input[1].split(":")[1].strip()) + 100000000000000
    length = int(program_input[2].split(":")[1].strip())

    password = "".join(char_at(seed, pos) for pos in range(start - 1, start + length - 1))
    print(password)

    return 0


if __name__ == '__main__':
    raise SystemExit(main())
