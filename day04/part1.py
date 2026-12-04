import argparse


def has_valid_period(barcode: str, period: int) -> bool:
    for offset in range(period):
        color = None
        for ch in barcode[offset::period]:
            if ch == "?":
                continue
            if color is None:
                color = ch
            elif ch != color:
                return False
    return True


def min_instructions(barcode: str) -> int:
    for period in range(1, len(barcode) + 1):
        if has_valid_period(barcode, period):
            return period
    return len(barcode)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--example")
    args = parser.parse_args()
    filename = "input.txt"
    if args.example:
        filename = f"example{args.example}.txt"

    with open(filename, "r") as file:
        program_input = [line.strip() for line in file.readlines()]

    print(sum(min_instructions(barcode) for barcode in program_input if barcode))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
