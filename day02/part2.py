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
        program_input = list(file.readlines())[0].strip()

    LETTERS = "roygbv"
    sequence = LETTERS*3

    distances = collections.defaultdict(dict)
    for letter in LETTERS:
        start_index = sequence.find(letter, 0)
        for letter2 in LETTERS:
            end_index = sequence.find(letter2, start_index + 1)
            distances[letter][letter2] = end_index - start_index

    custom_order = "rvbgyo"
    new_input = "".join(sorted(program_input, key=lambda val: custom_order.index(val)))

    distance = 0
    previous_letter = "r"
    for letter in new_input:
        distance += distances[previous_letter][letter]
        previous_letter = letter
    print(distance)
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
