from collections import Counter
from copy import deepcopy
from enum import StrEnum
import re

import numpy as np

from aocd import get_data
from myutils import apply_then_combine, gridify

ROUND_ROCK = "O"
CUBE_ROCK = "#"
EMPTY = "."


class Direction(StrEnum):
    NORTH = "north"
    WEST = "west"
    SOUTH = "south"
    EAST = "east"


def roll_np_row(row: np.array, reverse: bool = False) -> np.array:
    """Handle conversion of a row of rocks into and out of string form.
    TODO: this could be a decorator"""
    strline = "".join(row)
    rolled = roll_round_rocks(strline, reverse=reverse)
    return np.array([c for c in rolled])


def roll_round_rocks(line: str, reverse: bool = False) -> str:
    """Rolls all round rocks in a line (items in a row or col, represented by a string)
    all the way to one end (toward end of string if reverse is False, toward beginning
    if reverse is True). Keeps all cube rocks in place."""
    if set(line) == {CUBE_ROCK}:
        return line

    elif set(line).union({ROUND_ROCK, EMPTY}) == {ROUND_ROCK, EMPTY}:
        ctr = Counter(line)
        if reverse:
            return ROUND_ROCK * ctr[ROUND_ROCK] + EMPTY * ctr[EMPTY]
        else:
            return EMPTY * ctr[EMPTY] + ROUND_ROCK * ctr[ROUND_ROCK]

    return "".join(
        roll_round_rocks(part, reverse=reverse) for part in re.split(r"(#+)", line)
    )


def tilt_platform(grid: np.array, dir: Direction) -> np.array:
    new_grid = deepcopy(grid)  # overly defensive against mutating input object state?
    max_x, max_y = new_grid.shape
    if dir == Direction.NORTH:
        for col in range(max_y):
            new_grid[:, col] = roll_np_row(new_grid[:, col], reverse=True)
    elif dir == Direction.WEST:
        for row in range(max_x):
            new_grid[row] = roll_np_row(new_grid[row], reverse=True)
    elif dir == Direction.SOUTH:
        for col in range(max_y):
            new_grid[:, col] = roll_np_row(new_grid[:, col])
    elif dir == Direction.EAST:
        for row in range(max_x):
            new_grid[row] = roll_np_row(new_grid[row])
    else:
        raise ValueError("Direction must be 'north', 'east', 'south', or 'west'")
    return new_grid


def run_spin_cycle(grid: np.array) -> np.array:
    grid = tilt_platform(grid, Direction.NORTH)
    grid = tilt_platform(grid, Direction.WEST)
    grid = tilt_platform(grid, Direction.SOUTH)
    grid = tilt_platform(grid, Direction.EAST)
    return grid


def total_load(grid: np.array) -> int:
    max_x, _ = grid.shape
    round_rocks = [tuple(coord) for coord in np.argwhere(grid == ROUND_ROCK).tolist()]
    return apply_then_combine(round_rocks, lambda rr: max_x - rr[0])


def part1(input: str) -> int:
    grid = gridify(input)
    grid = tilt_platform(grid, Direction.NORTH)
    return total_load(grid)


SPIN_LIMIT = 1_000_000_000


def part2(input: str, max_spins=SPIN_LIMIT) -> int:
    grid = gridify(input)
    seen: dict[str, list[int]] = {}
    old_grids: dict[int, np.array] = {}
    spin = 1
    while spin < max_spins:
        grid = run_spin_cycle(grid)
        # workaround for np arrays being unhashable: de-gridify the grid!
        grid_hash = "\n".join(["".join(r) for r in grid])  #
        if grid_hash in seen:
            # TODO: understand mathematically why the cycle of spin states must
            # recur after first repeat / why existing pattern will never be broken
            print(f"Already saw pattern of spin {spin}:  at spin {seen[grid_hash]}!")
            cycle_start = seen[grid_hash]
            cycle_len = spin - cycle_start
            print(f"Cycle length: {cycle_len}")
            r = (max_spins - cycle_start) % cycle_len  # see comment below
            return total_load(old_grids[cycle_start + r])
        else:
            seen[grid_hash] = spin
        old_grids[spin] = grid
        spin += 1


"""
Long explanation of how this formula was derived:

When it says "Already saw pattern of cycle 138:  at [86]!" What is it saying?
It means: the cycle is 52 long, and starts at 86
Every integer n above 86 is expressible as 86 + 52k + r, where k is the number
of full cycles it's been since the start of one, and r is how far along we are
in the current cycle
Every integer 52 apart, from 86 onward, has the *same* value, so we can collapse
away the k term
which means that our answer is the total load of previously seen at index 86 + r
By algebra,
1_000_000_000 - 52k = 86 + r
999_999_914 - 52k = r, i.e. 999_999_914 % 52 = r
999_999_914 % 52 = 30, so you look at 86 + 30, which is grid after cycle 116
and it works!

Another example (based on test input): "Already saw pattern of cycle 10:  at [3]!"
It means: the cycle is 7 long, and starts at 3
Every integer n above 3 is expressible as 3 + 7k + r, where k is the number
of full cycles it's been since the start of one, and r is how far along we are
in the current cycle
which means that our answer is the total load previously seen at 3 + r
1_000_000_000 - 7k = 3 + r
999_999_997 - 7k = r, i.e. 999_999_997 % 7 = r
999_999_997 % 7 = 3, so 3 + 3 = 6, so you look at the grid after cycle 6. this is
correct.
"""

if __name__ == "__main__":
    input = get_data(year=2023, day=14)
    p1_ans = part1(input)
    print(f"Part 1 answer: {p1_ans}")
    print(f"Now running Part 2... This could take a few seconds...")
    p2_test = part2(input)
    print(f"Part 2 test: {p2_test}")
