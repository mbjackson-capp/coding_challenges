from collections import Counter

from aocd import get_data


def solve(input: str, is_part1: bool=True) -> int:
    num_list = [int(i) for i in input.split("\n")]
    ctr = Counter(num_list)
    freq_sort = sorted(
        [(k,v) for k, v in ctr.items()], 
        key=lambda x: x[1], 
        reverse=is_part1
    )
    return freq_sort[0][0] * freq_sort[1][0] * freq_sort[2][0]

if __name__ == '__main__':
    input = get_data(year=2026, day=1)
    print(f"Part 1 answer: {solve(input)}")
    print(f"Part 2 answer: {solve(input, is_part1=False)}")