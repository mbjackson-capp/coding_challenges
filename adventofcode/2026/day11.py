from functools import cache

from aocd import get_data
import re

test_input = """acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359"""

LESS_THAN = "<"
GREATER_THAN = ">"
MINUS = " - "
PLUS = " + "

# TODO: isolate some of the operation and condition finding so they can be
# used forward and reverse


@cache
def parse_line(line: str, invert: bool = False) -> tuple[func, func | None]:
    """Take in a text instruction and return the operation as a function,
    and the condition as a boolean expression."""
    line = line[line.index("=") :].strip()
    terms = re.split(r" if ", line)
    operation_str = terms[0]
    other_num = int(re.search(r"-?\d+", operation_str).group(0))
    if PLUS in operation_str:
        operation = (lambda x: x - other_num) if invert else (lambda x: x + other_num)
    elif MINUS in operation_str:
        operation = lambda x: other_num - x  # is its own inverse

    if len(terms) == 1:
        condition = None
    elif len(terms) == 2:
        condition_str = terms[1]
        comparand = int(re.search(r"-?\d+", condition_str).group(0))
        if LESS_THAN in condition_str:
            condition = lambda x: x < comparand
        elif GREATER_THAN in condition_str:
            condition = lambda x: x > comparand
    return operation, condition


def eval_line(acc: int, line: str, invert: bool = False) -> int:
    operation, condition = parse_line(line, invert=invert)
    if condition is None:
        return operation(acc)
    elif condition(acc):
        return operation(acc)
    return acc


def part1(input: str, to_locate: int = 2026) -> int:
    acc = to_locate
    for line in input.split("\n"):
        acc = eval_line(acc, line)
        # print(f"Evaluated '{line}'. Location id is now: {acc}")
    return acc


# TODO: consider having the cached function use (acc_new, operation, condition)
# as inputs instead so it's not repeatedly running parse_line() on the same line
@cache
def undo_line_short(acc_new: int, line: str) -> set[int]:
    """Show which old numbers could produce a new accumulator value given an
    instruction. Should return exactly 1 number when there's no conditional
    in the instruction, and at most 2 when there is a conditional in the instruction.
    TODO: figure out exactly when to return 2 values vs one
    """
    inverse_operation, condition = parse_line(line, invert=True)
    acc_old = inverse_operation(acc_new)
    if condition is None:
        return {acc_old}
    prior_accs = set()
    if condition(acc_old):
        prior_accs.add(acc_old)
    if not condition(acc_new):
        prior_accs.add(acc_new)
    return prior_accs


def undo_line_all(accs: set[int], line: str) -> set[int]:
    prior_accs = set()
    # TODO: parse the line once here, instead of a million times
    for acc in accs:
        prior_accs = prior_accs.union(undo_line_short(acc, line))
    return prior_accs


def part2(input: str, to_locate: int = 2026) -> int:
    accs = {to_locate}
    for i, line in enumerate(input.split("\n")[::-1]):
        print(f"now doing {i}th line from the bottom, {len(accs)} options live")
        accs = undo_line_all(accs, line)
    print(f"Final set: {accs}, len: {len(accs)}")
    return len(accs)


# Weird: from line 54 to 55, the options go DOWN from 65536 to 64847


def test_undo_line():
    assert undo_line_all({2026}, "acc = acc + -359") == {2385}


if __name__ == "__main__":
    input = get_data(year=2026, day=11)
    print(f"Part 1 answer: {part1(input)}")
    print(part2(test_input))
