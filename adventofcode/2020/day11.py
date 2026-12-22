from collections import Counter

from aocd import get_data
import numpy as np

from myutils import gridify, neighbors

# TODO: abstractify general principles of "cellular automata" shaped problems
# and put them in myutils

FLOOR = "."
SEAT_EMPTY = "L"
SEAT_OCCUPIED = "#"


def is_in_bounds(x_cur: int, y_cur: int, max_x: int, max_y: int) -> bool:
    return x_cur >= 0 and x_cur < max_x and y_cur >= 0 and y_cur < max_y


def relevant_seats_count(grid: np.array, x, y, is_part2: bool = False) -> Counter:
    max_x, max_y = grid.shape
    if is_part2:
        ctr = Counter({SEAT_EMPTY: 0, SEAT_OCCUPIED: 0})
        dir_steps = [
            (0, 1),
            (1, 1),
            (1, 0),
            (1, -1),
            (0, -1),
            (-1, -1),
            (-1, 0),
            (-1, 1),
        ]
        # for each of these, sweep out till edge of grid or a chair is spotted
        # if a chair is spotted, increase count of its status in ctr, else do nothing
        for dir_step in dir_steps:
            dx, dy = dir_step
            x_cur, y_cur = (x, y)
            while True:
                x_cur += dx
                y_cur += dy
                if not is_in_bounds(x_cur, y_cur, max_x, max_y):
                    break
                spot_cur = grid[(x_cur, y_cur)]
                if spot_cur in (SEAT_EMPTY, SEAT_OCCUPIED):
                    ctr[spot_cur] += 1
                    break
        return ctr
    else:
        return Counter(neighbors(grid, x, y, include_diag=True))


def apply_rules_round(grid: np.array, is_part2: bool = False) -> np.array:
    max_x, max_y = grid.shape
    seats = [tuple(coord) for coord in np.argwhere(grid == SEAT_EMPTY).tolist()] + [
        tuple(coord) for coord in np.argwhere(grid == SEAT_OCCUPIED).tolist()
    ]
    visible_occupant_tolerance = 5 if is_part2 else 4
    new_grid = np.full((max_x, max_y), FLOOR)
    for seat in seats:
        x, y = seat
        ctr = relevant_seats_count(grid, x, y, is_part2=is_part2)
        if (
            grid[seat] == SEAT_EMPTY
            and SEAT_OCCUPIED not in ctr
            or ctr[SEAT_OCCUPIED] == 0
        ):
            new_grid[seat] = SEAT_OCCUPIED
        elif (
            grid[seat] == SEAT_OCCUPIED
            and ctr[SEAT_OCCUPIED] >= visible_occupant_tolerance
        ):
            new_grid[seat] = SEAT_EMPTY
        else:
            new_grid[seat] = grid[seat]
    return new_grid


def solve(input: str, is_part2: bool = False) -> int:
    old_grid = gridify(input)
    max_x, max_y = old_grid.shape
    new_grid = np.full((max_x, max_y), FLOOR)
    rounds = 0
    while True:
        new_grid = apply_rules_round(old_grid, is_part2=is_part2)
        if np.array_equal(new_grid, old_grid):
            break
        old_grid = new_grid
        rounds += 1
    print(f"After {rounds} rounds, grid is stable!")
    return np.count_nonzero(new_grid == SEAT_OCCUPIED)


if __name__ == "__main__":
    input = get_data(year=2020, day=11)
    print(f"Now running Parts 1 and 2... Each could take a few seconds...")
    p1_ans = solve(input)
    print(f"Part 1 answer: {p1_ans}")
    p2_test = solve(input, is_part2=True)
    print(f"Part 2 answer: {p2_test}")
