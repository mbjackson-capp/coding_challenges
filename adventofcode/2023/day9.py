from itertools import pairwise

from aocd import get_data
from myutils import apply_then_combine

test_input = """0 3 6 9 12 15
1 3 6 10 15 21
10 13 16 21 30 45"""

def parse_numlists(input: str) -> list[list[int]]:
    lines = input.split("\n")
    return [[int(i) for i in line.split(" ")] for line in lines]


def list_differences_between(nums: list[int]) -> list[int]:
    return [p[1] - p[0] for p in pairwise(nums)]


def get_to_all_zero(nums: list[int]) -> dict:
    """Get the full set of nth-order lists of differences between integers in a
    list, up till the order at which the list of differences consists only of 
    0s. Returns all values as a dict for easy indexing to help with calculating
    extrapolated values for original list."""
    depths = {0: nums}
    latest = nums
    depth = 0
    while not all(d == 0 for d in latest):
        depth += 1 
        latest = list_differences_between(latest)
        depths[depth] = latest
    return depths


def next_in_sequence(nums: list[int]) -> int:
    depths = get_to_all_zero(nums)
    depths[max(depths)].append(0)
    next_up = max(depths) - 1
    while next_up >= 0:
        # Add last item of row below this to last item of this row
        new_item = depths[next_up + 1][-1] + depths[next_up][-1]
        depths[next_up].append(new_item) 
        next_up -= 1
    return depths[0][-1]


def extrapolate_backward(nums: list[int]) -> int:
    # TODO: this and previous function have same shell. unite those?
    depths = get_to_all_zero(nums)
    depths[max(depths)].insert(0, 0)
    next_up = max(depths) - 1
    while next_up >= 0:
        # subtract first item of row below from first item of this row
        new_item = depths[next_up][0] - depths[next_up + 1][0]
        depths[next_up].insert(0, new_item)
        next_up -=1
    return depths[0][0]


if __name__ == "__main__":
    input = get_data(year=2023, day=9)
    nums_lists = parse_numlists(input)
    p1_ans = apply_then_combine(nums_lists, next_in_sequence)
    print(f"Part 1 answer: {p1_ans}")
    p2_ans = apply_then_combine(nums_lists, extrapolate_backward)
    print(f"Part 2 answer: {p2_ans}")