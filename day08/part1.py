import argparse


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
    start = int(program_input[1].split(":")[1].strip())
    length = int(program_input[2].split(":")[1].strip())
    total_length = start + length
    key = seed

    index = 1
    while len(key) < total_length:
        section = key[index-1:index * 2 - 1]
        key += section[::-1]
        index += 1

    print(key[start-1:start+length-1])

    return 0


if __name__ == '__main__':
    raise SystemExit(main())
