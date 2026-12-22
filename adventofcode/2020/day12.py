from enum import StrEnum

from aocd import get_data

from myutils import manhattan_dist

ORIGIN = (0, 0)


class Direction(StrEnum):
    NORTH = "N"
    WEST = "W"
    SOUTH = "S"
    EAST = "E"


class TurnDirection(StrEnum):
    LEFT = "L"
    RIGHT = "R"


FORWARD = "F"


# used to aid with rotation
DIRS = [Direction.NORTH, Direction.EAST, Direction.SOUTH, Direction.WEST]
TURN_DIRS = [TurnDirection.LEFT, TurnDirection.RIGHT]

RIGHT_ANGLE_DEGREES = 90


class Ship:
    def __init__(self):
        self.x = 0
        self.y = 0
        self.waypoint_dx = 10
        self.waypoint_dy = 1
        self.heading = Direction.EAST

    @property
    def waypoint(self):
        return (self.x + self.waypoint_dx, self.y + self.waypoint_dy)

    def move_p1(self, dir: Direction | str, dist: int):
        if not isinstance(dist, int):
            raise ValueError("Move distance must be an integer")
        if dir == Direction.NORTH or (
            dir == FORWARD and self.heading == Direction.NORTH
        ):
            self.y += dist
        elif dir == Direction.EAST or (
            dir == FORWARD and self.heading == Direction.EAST
        ):
            self.x += dist
        elif dir == Direction.SOUTH or (
            dir == FORWARD and self.heading == Direction.SOUTH
        ):
            self.y -= dist
        elif dir == Direction.WEST or (
            dir == FORWARD and self.heading == Direction.WEST
        ):
            self.x -= dist
        else:
            raise ValueError("Direction must be N, E, S, W, or F")

    def move_waypoint(self, dir: Direction | str, dist: int):
        if not isinstance(dist, int):
            raise ValueError("Move distance must be an integer")
        if dir not in DIRS:
            raise ValueError("Direction must be one of [N, E, S, W]")
        if dir == Direction.NORTH:
            self.waypoint_dy += dist
        elif dir == Direction.EAST:
            self.waypoint_dx += dist
        elif dir == Direction.SOUTH:
            self.waypoint_dy -= dist
        elif dir == Direction.WEST:
            self.waypoint_dx -= dist

    def turn_ship(self, dir: TurnDirection, degs: int):
        assert degs % RIGHT_ANGLE_DEGREES == 0, "Turn angle should be a multiple of 90"
        shift = degs // RIGHT_ANGLE_DEGREES
        dir_ix = DIRS.index(self.heading)
        if dir == TurnDirection.LEFT:
            dir_ix = (dir_ix - shift) % len(DIRS)
        elif dir == TurnDirection.RIGHT:
            dir_ix = (dir_ix + shift) % len(DIRS)
        else:
            raise ValueError("Turn direction must be L or R")
        self.heading = DIRS[dir_ix]

    def rotate_waypoint(self, dir: TurnDirection, degs: int):
        assert degs % RIGHT_ANGLE_DEGREES == 0, "Turn angle should be a multiple of 90"
        # only three substantive cases occur: 180, (R90/L270), and (R270/L90)
        degs %= 360
        if degs == 0:  # should never happen but in case it's in some input
            pass
        if degs == 180:  # reflect
            new_dx = -self.waypoint_dx
            new_dy = -self.waypoint_dy
        elif (dir == TurnDirection.RIGHT and degs == 90) or (
            dir == TurnDirection.LEFT and degs == 270
        ):
            new_dx = self.waypoint_dy
            new_dy = -self.waypoint_dx
        elif (dir == TurnDirection.RIGHT and degs == 270) or (
            dir == TurnDirection.LEFT and degs == 90
        ):
            new_dx = -self.waypoint_dy
            new_dy = self.waypoint_dx

        self.waypoint_dx = new_dx
        self.waypoint_dy = new_dy

    def forward_p2(self, n: int):
        for _ in range(n):
            self.x += self.waypoint_dx
            self.y += self.waypoint_dy

    def __repr__(self):
        return f"Ship(({self.x},{self.y}), waypoint {self.waypoint}, heading:{self.heading})"

    def apply_instruction(self, instruction: str, is_part2: bool = False):
        val = int(instruction[1:])
        letter = instruction[0]

        if letter not in (DIRS + [FORWARD, TurnDirection.LEFT, TurnDirection.RIGHT]):
            raise ValueError("Not a valid instruction type")

        if is_part2:
            if letter in DIRS:
                self.move_waypoint(letter, val)
            elif letter in TURN_DIRS:
                self.rotate_waypoint(letter, val)
            elif letter == FORWARD:
                self.forward_p2(val)
        else:
            if letter in DIRS or letter == FORWARD:
                self.move_p1(letter, val)
            elif letter in TURN_DIRS:
                self.turn_ship(letter, val)


def solve(input: str, is_part2: bool = False) -> int:
    instructions = input.split("\n")
    s = Ship()
    for instr in instructions:
        s.apply_instruction(instr, is_part2=is_part2)
    return manhattan_dist((s.x, s.y), ORIGIN)


if __name__ == "__main__":
    input = get_data(year=2020, day=12)
    p1_ans = solve(input)
    print(f"Part 1 answer: {p1_ans}")
    p2_ans = solve(input, is_part2=True)
    print(f"Part 2 answer: {p2_ans}")
