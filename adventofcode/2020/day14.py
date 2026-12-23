from collections import Counter
from functools import cache
import re

from aocd import get_data

test_input = """mask = XXXXXXXXXXXXXXXXXXXXXXXXXXXXX1XXXX0X
mem[8] = 11
mem[7] = 101
mem[8] = 0"""

test_program = test_input.split("\n")


def to_36bit(n: int) -> str:
    """Return the binary representation of an integer, padded to 36 bits.
    Does not use the '0b' Python prefix."""
    return bin(n)[2:].rjust(36, "0")


@cache
def all_binary_numbers_of_length(n: int) -> list[str]:
    """Recursive function to generate strings representing all possible binary
    numbers of a particular bit length. Starts to bog down around n=20; in my
    input the most it gets called for is about n = 9"""
    if n < 1 or not isinstance(n, int):
        raise ValueError(f"n must be an integer >= 1, got {n}")
    if n == 1:  # base case
        return ["0", "1"]
    else:  # recursive step: append each new possible digit to each previous option
        prev = all_binary_numbers_of_length(n - 1)
        return ["0" + num for num in prev] + ["1" + num for num in prev]


def all_floating_addresses(mask: str, orig_bin_address: str) -> list[str]:
    bin_addresses = []
    float_fills = [
        (char for char in n) for n in all_binary_numbers_of_length(Counter(mask)["X"])
    ]
    for ff in float_fills:
        new_bin_address = ""
        for i, mask_digit in enumerate(mask):
            if mask_digit == "0":
                new_bin_address += orig_bin_address[i]
            elif mask_digit == "1":
                new_bin_address += "1"
            elif mask_digit == "X":
                new_bin_address += next(ff)
        bin_addresses.append(new_bin_address)
    return bin_addresses


def run_program(program: list[str], is_part2: bool = False) -> dict[int, int]:
    mem: dict[int, int] = {}
    mask = "X" * 36
    for line in program:
        if line.startswith("mask = "):
            mask = line[7:]
        elif line.startswith("mem"):
            if is_part2:
                orig_address, val = [int(i) for i in re.findall(r"\d+", line)]
                bin_orig_address = to_36bit(orig_address)
                bin_new_addresses = all_floating_addresses(mask, bin_orig_address)
                for bin_new_address in bin_new_addresses:
                    new_address = int(bin_new_address, 2)
                    mem[new_address] = val
            else:
                address, orig_val = [int(i) for i in re.findall(r"\d+", line)]
                bin_orig_val = to_36bit(orig_val)
                new_bin_val = ""
                for i, mask_digit in enumerate(mask):
                    if mask_digit == "X":
                        new_bin_val += bin_orig_val[i]
                    elif mask_digit in ("0", "1"):
                        new_bin_val += mask_digit
                mem[address] = int(new_bin_val, 2)
    return sum(mem.values())


if __name__ == "__main__":
    input = get_data(year=2020, day=14).split("\n")
    p1_ans = run_program(input)
    print(f"Part 1 answer: {p1_ans}")
    p2_ans = run_program(input, is_part2=True)
    print(f"Part 2 answer: {p2_ans}")
