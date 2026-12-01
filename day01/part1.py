import collections
import argparse

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--example", action="store_true")
    args = parser.parse_args()
    filename = "input.txt"
    if args.example:
        filename = "example.txt"

    data = collections.defaultdict(int)
    with open(filename, 'r') as file:
        for line in file.readlines():
            data[int(line.strip())] += 1

    counts = []
    for value, count in dict(data).items():
        counts.append((value, count))
    sorted_counts = sorted(counts, key=lambda x: x[1], reverse=True)
    print(sorted_counts[0][0] * sorted_counts[1][0] * sorted_counts[2][0])
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
