from collections import Counter

from aocd import get_data

WAYPOINT_PATTERN = "roygbv"

def is_valid_color(color: str) -> bool:
    return len(color) == 1 and color in WAYPOINT_PATTERN


def dist_to_next_waypoint(cur_color: str, next_color: str) -> int:
    if not (is_valid_color(cur_color) and is_valid_color(next_color)):
        raise ValueError(f"{cur_color} and {next_color} not both in 'roygbv'")
    cur_ix = WAYPOINT_PATTERN.index(cur_color)
    next_ix = WAYPOINT_PATTERN.index(next_color)
    indices_dist = abs(cur_ix - next_ix)
    if cur_ix < next_ix:
        return indices_dist
    else:
        return 6 - indices_dist


def part1(program: str) -> int:
    robot_pos = "r"
    steps = 0 # could redo using itertools.pairwise & apply_then_combine
    for waypoint in program:
        steps += dist_to_next_waypoint(robot_pos, waypoint)
        robot_pos = waypoint
    return steps


def part2(program: str) -> int:
    """
    For each next step, look at a counter of all remaining possible steps to
    take from the original program, then greedily take the next one out that
    maximizes distance on this step. Do this until there's nothing left to pick.
    """
    choices = Counter(program)
    robot_pos = "r"
    steps = 0
    while choices:
        dists = {c: dist_to_next_waypoint(robot_pos, c) for c in choices}
        chosen = next(
            c for c in choices 
            if dist_to_next_waypoint(robot_pos, c) == 
            max(dists.values())
        )
        steps += dist_to_next_waypoint(robot_pos, chosen)
        robot_pos = chosen
        choices[chosen] -= 1
        if choices[chosen] == 0:
            del choices[chosen]
    return steps


if __name__ == '__main__':
    input = get_data(year=2026, day=2)
    print(f"Part 1 solution: {part1(input)}")
    print(f"Part 2 solution: {part2(input)}")