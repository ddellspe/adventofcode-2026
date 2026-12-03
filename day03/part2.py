import collections
import argparse

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--example")
    args = parser.parse_args()
    filename = "input.txt"
    if args.example:
        filename = f"example{args.example}.txt"

    program_input = ""
    with open(filename, 'r') as file:
        program_input = [line.strip() for line in file.readlines()]

    corners = set()
    height = len(program_input)
    width = len(program_input[0])
    max_size = min(height, width)
    for y, line in enumerate(program_input):
        for x, val in enumerate(line):
            if val == '#':
                corners.add((x, y))

    #only check from top-left corner to bottom-right
    squares = set()
    for y in range(height):
        for x in range(width):
            if (x, y) in corners:
                for length in range(1, max_size):
                    for d in range(length):
                        if (x + length - d, y + d) in corners and (x - d, y + length - d) in corners and (x + length - d - d, y + length) in corners:
                            squares.add(((x, y), length, d, ((x, y), (x + length - d, y + d), (x + length - d - 2, y + length), (x - d, y + length - d))))

    print(len(squares))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
