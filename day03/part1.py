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
                dim = min((max_size - x), (max_size - y))
                for length in range(1, dim):
                    if (x + length, y + length) in corners and (x, y + length) in corners and (x + length, y) in corners:
                        squares.add(((x, y), length))

    print(len(squares))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
