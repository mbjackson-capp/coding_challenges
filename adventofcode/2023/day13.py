from copy import deepcopy
from enum import Enum
import numpy as np

from aocd import get_data
from myutils import gridify

test_input = """#.##..##.
..#.##.#.
##......#
##......#
..#.##.#.
..##..##.
#.#.##.#.

#...##..#
#....#..#
..##..###
#####.##.
#####.##.
..##..###
#....#..#"""

ASH = "."
ROCKS = "#"


class LineType(Enum):
    HORIZONTAL = 0
    VERTICAL = 1


def find_reflection_line(grid: np.array) -> tuple[LineType | None, int | None]:
    x_max, y_max = grid.shape
    # Assumed: each map has exactly one reflection i.e. it's horizontal xor vertical
    # TODO: you can't assume that; if there are two you have to return both, then
    # run equality checks against that.
    # Or add an optional "ignore" param to keep type signature as is
    for ix in range(x_max - 1):  # check for horizontal reflection
        reflection_checks = produce_reflection_checks(ix, x_max)
        # need to use two all()s: outer all() is that each row matches the
        # potential reflect, inner all() is that each entry within the row
        # matches the corresponding entry in the other one.
        if all(all(grid[check[0]] == grid[check[1]]) for check in reflection_checks):
            return (LineType.HORIZONTAL, ix + 1)

    for iy in range(y_max - 1):  # check for vertical reflection
        reflection_checks = produce_reflection_checks(iy, y_max)
        if all(
            all(grid[:, check[0]] == grid[:, check[1]]) for check in reflection_checks
        ):
            return (LineType.VERTICAL, iy + 1)

    # if this is run after a smudge removal attempt and no reflection line exists
    return (None, None)


def produce_reflection_checks(
    ix: int, max_ix: int
) -> list[tuple[int, int]]:  # todo, make it a Generator/Iterator
    """Helper method to get the list of pairs of columns to check for equality
    in a center-outward order, when testing for reflection. ix represents the
    left column to start with in horizontal checks, and the upper column to start
    with in vertical checks. In vertical checks, 'right' represents the lower
    column of the two.

    Asserts ensure that checks stop at the relevant bounds of a grid."""
    assert ix < max_ix, "Index to start at must be at least one row set back from edge"
    assert ix >= 0, "Index cannot be negative"
    left = ix
    right = ix + 1
    result = []
    while left >= 0 and right < max_ix:
        result.append((left, right))
        left -= 1
        right += 1
    return result


def solve(input: str, find_func) -> int:
    # This could also be an apply-then-combine with more graceful handling of
    # the enums
    total = 0
    grids = [gridify(i) for i in input.split("\n\n")]
    for grid in grids:
        orientation, num = find_func(grid)
        if orientation == LineType.HORIZONTAL:
            total += 100 * num
        elif orientation == LineType.VERTICAL:
            total += num
    return total


def find_unsmudged_reflection_line(grid_orig: np.array) -> tuple[LineType, int]:
    # ideally this wouldn't be O(mn) on an m x n grid lmao but unless it's
    # hideously slow it's fine for inputs of these size ig
    old_line = find_reflection_line(grid_orig)
    max_x, max_y = grid_orig.shape
    for x in range(max_x):
        for y in range(max_y):
            grid = deepcopy(grid_orig)
            if grid[x][y] == ASH:
                grid[x][y] = ROCKS
            elif grid[x][y] == ROCKS:
                grid[x][y] = ASH
            new_line = find_reflection_line(grid)
            orientation, num = new_line
            # original line might not *necessarily* be valid,  but if it *is*
            # valid, the new line can't be the same as it
            if orientation is not None and num is not None and new_line != old_line:
                print(f"Smudge removal succeeds at ({x}, {y})")
                print(f"New reflection line: {orientation, num}")
                return orientation, num


if __name__ == "__main__":
    input = get_data(year=2023, day=13)
    p1_ans = solve(input, find_reflection_line)
    print(f"Part 1 answer: {p1_ans}")
    p2_ans = solve(input, find_unsmudged_reflection_line)
    print(f"Part 2 test: {p2_ans}")
