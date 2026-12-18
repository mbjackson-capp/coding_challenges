from dataclasses import dataclass
import re

from aocd import get_data

from myutils import apply_then_combine

DASH_OP_CHAR = "-"
EQUALS_OP_CHAR = "="


def run_HASH_algorithm(string: str) -> int:
    cur_val = 0
    for c in string:
        cur_val += ord(c)
        cur_val *= 17
        cur_val %= 256
    return cur_val


def part1(input: str) -> int:
    inputs = input.replace("\n", "").split(",")
    return apply_then_combine(inputs, run_HASH_algorithm)


@dataclass
class Lens:
    label: str
    focal_length: int

    def __post_init__(self):
        if not isinstance(self.focal_length, int) and self.focal_length not in range(
            1, 10
        ):
            raise ValueError(
                "Lens focal length must be an integer between 1 and 9 inclusive"
            )

    def __repr__(self):
        return f"[{self.label} {self.focal_length}]"


type Box = list[Lens]  # 'front' is index 0 and 'behind' is index -1


def total_focusing_power(boxes: dict[int, Box]) -> int:
    """Obtain the total focusing power of all lenses within a set of boxes."""
    total_fp = 0
    for box_num, box in boxes.items():
        for slot_num, lens in enumerate(box):
            lens_fp = (box_num + 1) * (slot_num + 1) * lens.focal_length
            total_fp += lens_fp
    return total_fp


def run_operation(op: str, boxes: dict[int, Box]) -> dict[int, Box]:
    """Helper function for part2(). Applies the result of running one step of
    the HASHMAP procedure to a set of boxes, returning the state of boxes after
    the operation is applied."""
    if EQUALS_OP_CHAR in op:
        op_char = EQUALS_OP_CHAR
    elif DASH_OP_CHAR in op:
        op_char = DASH_OP_CHAR
    else:
        raise ValueError("Valid operation character ('-' or '=') not found")
    label = re.split(r"-|=", op)[0]
    box_num = run_HASH_algorithm(label)

    try:
        label_ix = next(ix for ix, l in enumerate(boxes[box_num]) if l.label == label)
    except StopIteration:  # i.e. if next() is tried on an empty iterator
        label_ix = None

    if op_char == DASH_OP_CHAR:
        if label_ix is not None:
            boxes[box_num].pop(label_ix)
        return boxes

    elif op_char == EQUALS_OP_CHAR:
        new_fl = int(op[-1])
        if label_ix is None:
            boxes[box_num].append(Lens(label, new_fl))  # put lens 'behind' others
        else:
            boxes[box_num][label_ix].focal_length = new_fl  # swap out
        return boxes


def part2(input: str, debug: bool = False) -> int:
    # TODO: this is also almost apply_then_combine shaped...
    boxes = {box: [] for box in range(256)}
    ops = input.replace("\n", "").split(",")
    for op in ops:
        boxes = run_operation(op, boxes)
        if debug:
            print(f"After '{op}':")
            for box_num, box in boxes.items():
                if box:
                    print(f"Box {box_num}: {box}")
    return total_focusing_power(boxes)


if __name__ == "__main__":
    input = get_data(year=2023, day=15)
    p1_ans = part1(input)
    print(f"Part 1 answer: {p1_ans}")
    p2_ans = part2(input)
    print(f"Part 2 answer: {p2_ans}")
