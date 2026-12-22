from math import inf

from aocd import get_data

from myutils.discrete import solve_chinese_remainder_problem


def minutes_to_wait(bus_id: int, t_min: int) -> int:
    """Get the integer division of t_min into bus_id. The next bus must come
    exactly bus_id minutes after that"""
    return bus_id - (t_min % bus_id)


def parse_input(input: str) -> int:
    args = input.split("\n")
    t_min = int(args[0])
    buses = [int(i) if i != "x" else "x" for i in args[1].split(",")]
    return t_min, buses


def part1(input: str) -> int:
    t_min, buses = parse_input(input)
    min_minutes = inf
    min_busid = None
    for bus in buses:
        if bus == "x":
            continue
        mtw = minutes_to_wait(bus, t_min)
        if mtw < min_minutes:
            min_busid = bus
            min_minutes = mtw
    return min_minutes * min_busid


def part2(input: str) -> int:
    """Use the buses' ids and the "number of minutes after t" for each bus to
    construct a set of modular congruences, then use the Chinese remainder theorem
    (https://mathworld.wolfram.com/ChineseRemainderTheorem.html) to find the
    earliest time t that satisfies the congruences.

    Example: Let's say the buses list is [7, 13, x, x, 59, x, 31, 19]. Then:
    t % 7 == 0 (t is congruent to 0 mod 7)
    t % 13 == 1 (t is congruent to 1 mod 13)
    t % 59 == 4 (t is congruent to 4 mod 59)
    t % 31 == 6 (t is congruent to 6 mod 31)
    t % 19 == 7 (t is congruent to 0 mod 7)

    NOTE: For some reason, my code to produce an actual CRT solution is incorrect,
    but subtracting its return value from the modulus produces the correct answer
    in every test case. TODO: investigate why.
    """
    _, buses = parse_input(input)
    congruences = []
    for rem, bus in enumerate(buses):
        if bus == "x":
            continue
        cong = (rem, bus)
        # i.e. "target time t is congruent to this remainder, modulo bus's id"
        congruences.append(cong)
    # NOTE: This will error if the bus IDs are not pairwise coprime
    crt_sum, solution_mod = solve_chinese_remainder_problem(congruences)
    return solution_mod - crt_sum


if __name__ == "__main__":
    input = get_data(year=2020, day=13)
    print(f"Part 1 solution: {part1(input)}")
    print(f"Part 2 solution: {part2(input)}")
