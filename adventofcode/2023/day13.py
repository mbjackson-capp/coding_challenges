from copy import deepcopy
from enum import Enum

import numpy as np
from aocd import get_data

from myutils import apply_then_combine, gridify

ASH = "."
ROCKS = "#"


class LineType(Enum):
    HORIZONTAL = 0
    VERTICAL = 1


def find_reflection_lines(grid: np.array) -> list[tuple[LineType, int]]:
    """Determines if a map has a reflection line as defined in problem statement;
    if so, for each such line, returns the orientation + number of horizontal lines
    above it if horizontal, or number of vertical lines left of it if vertical.

    In Part 1, it's assumed that each grid has exactly one valid reflection line,
    but in Part 2, you can't assume that anymore. So it'll return any reflection
    lines that exist in the relevant format. If this is run after a smudge
    removal attempt and no reflection line exists, it'll return the empty list."""
    x_max, y_max = grid.shape
    answers = []
    for ix in range(x_max - 1):  # check for horizontal reflection
        reflection_checks = produce_reflection_checks(ix, x_max)
        # need to use two all()s: outer all() is that each row matches the
        # potential reflect, inner all() is that each entry within the row
        # matches the corresponding entry in the other one.
        if all(all(grid[check[0]] == grid[check[1]]) for check in reflection_checks):
            answer = (LineType.HORIZONTAL, ix + 1)
            answers.append(answer)

    for iy in range(y_max - 1):  # check for vertical reflection
        reflection_checks = produce_reflection_checks(iy, y_max)
        if all(
            all(grid[:, check[0]] == grid[:, check[1]]) for check in reflection_checks
        ):
            answer = (LineType.VERTICAL, iy + 1)
            answers.append(answer)

    return answers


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


def find_unsmudged_reflection_line(grid_orig: np.array) -> tuple[LineType, int]:
    """Brute-force each possible smudge-fix spot until a map with a different
    reflection line than the original is found. Returns only the new reflection
    line if such a line exists."""
    # ideally this wouldn't be O(mn) solution on an m x n grid lmao but since it's
    # not hideously slow, i declare it fine for inputs of these size.
    old_line = find_reflection_lines(grid_orig)[0]
    max_x, max_y = grid_orig.shape
    for x in range(max_x):
        for y in range(max_y):
            grid = deepcopy(grid_orig)
            if grid[x][y] == ASH:
                grid[x][y] = ROCKS
            elif grid[x][y] == ROCKS:
                grid[x][y] = ASH
            answers = find_reflection_lines(grid)
            for answer in answers:
                if answer != old_line:
                    return answer


def solve_grid(grid: np.array, is_part2: bool = False) -> int:
    orientation, num = (
        find_unsmudged_reflection_line(grid)
        if is_part2
        else find_reflection_lines(grid)[0]
    )

    if orientation == LineType.HORIZONTAL:
        return 100 * num
    elif orientation == LineType.VERTICAL:
        return num


if __name__ == "__main__":
    input = get_data(year=2023, day=13)
    grids = [gridify(i) for i in input.split("\n\n")]
    p1_ans = apply_then_combine(grids, solve_grid)
    print(f"Part 1 answer: {p1_ans}")
    p2_ans = apply_then_combine(grids, lambda g: solve_grid(g, is_part2=True))
    print(f"Part 2 answer: {p2_ans}")
