from collections import Counter

from aocd import get_data

# General principle: build the Dikjstra/BFS as you fly it, checking in real time
# whether each neighbor is wall, invalid, or open, then evaluating only the
# paths that are through open space entirely.
# Grid is infinite so numpy representation is a bad idea

type Coord2d = tuple[int, int]

FAVORITE_NUMBER = int(get_data(year=2016, day=13))

P2_LIMIT = 50

WAITING_AREA: Coord2d = (1, 1)
test_end: Coord2d = (7, 4)
p1_end: Coord2d = (31, 39)


def is_open_space(coord: Coord2d, favorite_number: int = FAVORITE_NUMBER) -> bool:
    x, y = coord
    if x < 0 or y < 0:
        return False  # Negative value; invalid
    formula_val = (x**2) + (3 * x) + (2 * x * y) + y + (y**2) + favorite_number
    binary_rep = format(formula_val, "b")
    if Counter(binary_rep)["1"] % 2 == 0:
        return True  # Open space
    return False  # Wall


def neighbor_locs(loc: Coord2d, include_diag: bool = False) -> list[Coord2d]:
    """No-grid implementation of myutils.neighbor_locs"""
    x, y = loc
    nls = []
    for dx in range(-1, 2):
        for dy in range(-1, 2):
            if dx == dy == 0:
                continue
            if not include_diag and dx != 0 and dy != 0:
                continue
            else:
                this_x = x + dx
                this_y = y + dy
                if this_x >= 0 and this_y >= 0:
                    nls.append((this_x, this_y))
    return nls


def blind_bfs(
    start: Coord2d = WAITING_AREA,
    goal: Coord2d = p1_end,
    favorite_number: int = FAVORITE_NUMBER,
    is_part2: bool = False,
) -> int:
    """Navigate through an infinite cubicle maze to find the length of the shortest
    path between a start coordinate and an end coordinate.
    Simplified breadth-first search (BFS)."""
    if is_part2:
        goal = None

    so_far: dict[Coord2d, int] = {}
    so_far[start] = 0
    q = [start]

    while q and (goal not in so_far):
        cur = q.pop(0)
        for nbr in neighbor_locs(cur):
            if is_open_space(nbr, favorite_number=favorite_number):
                next = so_far[cur] + 1
                if nbr not in so_far or next < so_far[nbr]:
                    so_far[nbr] = next
                    if not is_part2 or next < P2_LIMIT:
                        q.append(nbr)

    if is_part2:
        p2_ans = len([k for k in so_far if so_far[k] <= P2_LIMIT])
        return p2_ans
    else:
        return so_far[goal]


if __name__ == "__main__":
    print(f"Part 1 answer: {blind_bfs()}")
    print(f"Part 2 answer: {blind_bfs(is_part2=True)}")
