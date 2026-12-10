from dataclasses import field
from enum import StrEnum
import heapq
from math import inf, prod

import numpy as np

from aocd import get_data
from myutils import (
    apply_then_combine,
    function_timer,
    gridify,
    manhattan_dist,
    neighbor_locs,
)

type Coord2d = tuple[int, int]

type RobotsState = tuple[Coord2d, ...]

ROBOT = "@"
PATH = "."
CRYSTAL = "#"
SHELTER = "S"


class Instruction(StrEnum):
    UP = "U"
    DOWN = "D"
    RIGHT = "R"
    LEFT = "L"


ALL_INSTRUCTIONS = [
    Instruction.UP,
    Instruction.DOWN,
    Instruction.LEFT,
    Instruction.RIGHT,
]


def get_regions(input: str) -> list[np.array]:
    return [gridify(r) for r in input.split("\n\n")]


def dijkstra(
    arr,
    start_node: Coord2d = (0, 0),
    end_node: Coord2d | None = None,
    obstacles: list[str] = field(default_factory=list),
):
    """Quick and dirty implementation of Dijkstra's algorithm (effectively its
    reduction to BFS) on a numpy array of strings. Returns inf if there is no
    obstacle-free path from start_node to end_node; otherwise returns the shortest
    path length."""
    max_x, max_y = arr.shape
    if end_node is None:
        end_node = (max_x - 1, max_y - 1)

    distances = {}
    for x in range(max_x):
        for y in range(max_y):
            node = (x, y)
            distances[node] = 0 if node == start_node else inf

    priority_queue = [(0, start_node)]

    while len(priority_queue) > 0:
        curr_dist, curr_node = heapq.heappop(priority_queue)
        curr_x, curr_y = curr_node
        neighbors = [
            pt for pt in neighbor_locs(arr, curr_x, curr_y) if arr[pt] not in obstacles
        ]
        for neighbor in neighbors:
            neigh_dist = curr_dist + 1
            if neigh_dist < distances[neighbor]:
                distances[neighbor] = neigh_dist
                heapq.heappush(priority_queue, (neigh_dist, neighbor))

    return distances[end_node]


def min_p1_instructions(region: np.array) -> int:
    robots = [tuple(coord) for coord in np.argwhere(region == ROBOT).tolist()]
    shelters = [tuple(coord) for coord in np.argwhere(region == SHELTER).tolist()]
    # TODO: this is an internal apply_then_combine
    total = 0
    for robot in robots:
        min_instructions = inf
        for shelter in shelters:
            new_attempt = dijkstra(
                region, start_node=robot, end_node=shelter, obstacles=[CRYSTAL]
            )
            if new_attempt < min_instructions:
                min_instructions = new_attempt
        total += min_instructions
    return total


def move_robot(
    pos: Coord2d,
    region: np.array,
    instruction: Instruction,
    obstacles: list[str] = [CRYSTAL],
) -> Coord2d:
    assert (
        instruction in ALL_INSTRUCTIONS
    ), f"Instruction must be U, D, L, or R, got '{instruction}'"
    x, y = pos
    if instruction == Instruction.UP:
        new_pos = (x - 1, y)
    elif instruction == Instruction.DOWN:
        new_pos = (x + 1, y)
    elif instruction == Instruction.RIGHT:
        new_pos = (x, y + 1)
    elif instruction == Instruction.LEFT:
        new_pos = (x, y - 1)

    if region[new_pos] in obstacles:  # can't move there, something's in the way
        return pos
    return new_pos


def astar_heuristic(cur_state: RobotsState, goal_state: RobotsState) -> int:
    # uses max() so that states with some robot especially close to its shelter
    # have higher priority than solutions where no robot is very close, and
    # so that units of heuristic and steps taken so far are roughly comparable
    return max(
        manhattan_dist(cur_state[i], goal_state[i]) for i, _ in enumerate(goal_state)
    )


@function_timer
def min_p2_instructions(region: np.array) -> int:
    """Compute the minimum number of instructions needed to get all robots
    to a shelter in 'broadcast mode', in which a single directional instruction
    is given to all robots simultaneously. Implements a version of A* through the
    space of possible locations of all the robots. Assumes, as in the case of all
    provided input, that the robot-shelter relationship is 1-to-1 and each robot
    proceeds in an isolated subregion with exactly one shelter.

    NOTE: runtime scale poorly with the number of robots, with a particularly large
    jump between ~1sec at n=9 and ~45sec at n=10. In my input data, one region
    is especially wide, with 12 robots; expect execution on similarly wide regions
    to take up to 1 minute to complete.

    Indebted to https://www.redblobgames.com/pathfinding/a-star/implementation.html#python-astar
    """
    start_state = tuple(tuple(coord) for coord in np.argwhere(region == ROBOT).tolist())
    goal_state = tuple(
        tuple(coord) for coord in np.argwhere(region == SHELTER).tolist()
    )

    steps_so_far: dict[RobotsState, int] = {}
    steps_so_far[start_state] = 0

    pq = [(0, start_state)]

    # terminate immediately upon seeing goal state
    while pq and (goal_state not in steps_so_far):
        _, cur_state = heapq.heappop(pq)
        for instruction in ALL_INSTRUCTIONS:
            next_state = tuple(move_robot(r, region, instruction) for r in cur_state)
            next_steps = steps_so_far[cur_state] + 1
            if next_state not in steps_so_far or next_steps < steps_so_far[next_state]:
                steps_so_far[next_state] = steps_so_far[cur_state] + 1
                priority = next_steps + astar_heuristic(next_state, goal_state)
                heapq.heappush(pq, (priority, next_state))
            else:
                continue

    print(f"{len(steps_so_far)} states seen, answer {steps_so_far[goal_state]}")
    return steps_so_far[goal_state]


if __name__ == "__main__":
    regions = get_regions(get_data(year=2026, day=10))
    print(f"Part 1 answer: {apply_then_combine(regions, min_p1_instructions, prod)}")
    print(f"Now doing Part 2...This could take a few minutes...")
    print(f"Part 2 answer: {apply_then_combine(regions, min_p2_instructions, prod)}")
