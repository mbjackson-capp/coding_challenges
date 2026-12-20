from aocd import get_data


def is_2sum_from_previous_nums(num: int, previous_nums: list[int]) -> bool:
    for p in previous_nums:
        complement = num - p
        if complement in previous_nums:
            return True
    return False


def find_first_invalid_number(nums: list[int], preamble_size: int = 25) -> int:
    for i in range(preamble_size, len(nums)):
        previous_nums = nums[i - preamble_size : i]
        num = nums[i]
        if not is_2sum_from_previous_nums(num, previous_nums):
            return num
    return None


def find_encryption_sublist(nums: list[int], target_num: int) -> int:
    """Find a contiguous subrange of nums that sum exactly to target_num."""
    for i, _ in enumerate(nums):
        sublist = []
        for j in range(i, len(nums)):
            sublist.append(nums[j])
            if sum(sublist) == target_num:
                return sublist
            elif sum(sublist) > target_num:
                # "go bust" a la blackjack. try again with a new list from index i+1
                break


def solve(input: str) -> tuple[int, int]:
    nums = [int(i) for i in input.split("\n")]
    p1_ans = find_first_invalid_number(nums)
    p2_sublist = find_encryption_sublist(nums, p1_ans)
    p2_ans = min(p2_sublist) + max(p2_sublist)
    return p1_ans, p2_ans


if __name__ == "__main__":
    input = get_data(year=2020, day=9)
    p1_ans, p2_ans = solve(input)
    print(f"Part 1 answer: {p1_ans}")
    print(f"Part 2 answer: {p2_ans}")
