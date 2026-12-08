from functools import cache

from aocd import get_data

ARROW = "->"
DIGIT_LIMIT = 4


### Button operation helper functions


def append(A: int, val: int) -> int:
    if val == 0:
        return A
    return int(str(val) + str(A))


# NOTE: times and divide-by buttons use native Python implementation


def replace_with(A: int, B: int, val: int) -> int:
    return int(str(val).replace(str(A), str(B)))


def octal(val):
    return int(str(oct(val)[2:]))


def bksp(val):
    if len(str(val)) == 1:
        return 0
    return int(str(val)[:-1])


### Button apparatus


def is_valid_button(button: str):
    """Check whether input string represents a valid microwave button."""
    if button[0] != "[" or button[-1] != "]":
        return False

    button_stripped = button.strip("[]")
    if button_stripped.isnumeric():
        return True
    if button_stripped in ("oct", "bksp"):
        return True
    if button_stripped.startswith(("/", "*")) and button_stripped[1:].isnumeric():
        return True
    if ARROW in button_stripped:
        before, after = button_stripped.split(ARROW)
        if before.isnumeric() and after.isnumeric():
            return True
    return False


@cache
def press_button(button: str, val: int) -> int:
    """Simulate what pressing a button would do to a microwave value.
    Assumes the safety is always on, since part 1 buttons by construction don't
    ever exceed 4 digits"""
    if not is_valid_button(button):
        raise ValueError(f"{button} is not a valid button")

    button_stripped = button.strip("[]")
    if button_stripped.isnumeric():
        A = int(button_stripped)
        new_val = append(A, val)
    elif button_stripped.startswith("*"):
        A = int(button_stripped[1:])
        new_val = A * val
    elif button_stripped.startswith("/"):
        A = int(button_stripped[1:])
        new_val = val // A
    elif ARROW in button_stripped:
        A, B = (int(i) for i in button_stripped.split(ARROW))
        new_val = replace_with(A, B, val)
    elif button_stripped == "oct":
        new_val = octal(val)
    elif button_stripped == "bksp":
        new_val = bksp(val)

    # Safety feature
    if len(str(new_val)) > DIGIT_LIMIT:
        return val
    return new_val


### Workhorse methods for solving problem


@cache
def obtainable_in_at_most_n_presses(
    val: int, buttons: tuple[str], n: int = 0
) -> set[int]:
    """Recursive function for obtaining the set of all numbers obtainable by
    pushing n or fewer buttons on a microwave whose current value is val."""
    if n < 0:
        raise ValueError("Cannot push a negative number of buttons")
    if not isinstance(n, int):
        raise TypeError("Cannot push a non-integer number of buttons")

    obtainable_set = {val}
    if n == 0:  # base case: no buttons to press, value stays same
        return obtainable_set
    else:
        # recursive step: consider result of pressing a button once
        for b in buttons:
            pressed_val = press_button(b, val)
            obtainable_set = obtainable_set.union(
                obtainable_in_at_most_n_presses(pressed_val, buttons, n=n - 1)
            )
        return obtainable_set


def part1(input: str, n=3) -> int:
    buttons = tuple(input.split(" "))
    all_vals = sorted(obtainable_in_at_most_n_presses(0, buttons, n=n))
    return sum(all_vals)


def part2(input: str) -> int:
    """Instead of modifying the recursive function to allow infinite button presses,
    which will exceed max recursion depth, iterate upwards from n=0 until two
    successive n produce the same sum, which means that additional button presses
    cannot discover any new numbers within the 4-digit limit. (Does it though?)
    May take a few seconds."""
    buttons = tuple(input.split(" "))
    n = 0
    last_set_seen = set()
    while True:
        this_set = obtainable_in_at_most_n_presses(0, buttons, n=n)
        if this_set == last_set_seen:
            return sum(this_set)
        else:
            last_set_seen = this_set
            n += 1


if __name__ == "__main__":
    input = get_data(year=2026, day=5)
    print(f"Part 1 answer: {part1(input)}")
    print("Now calculating Part 2...this may take a few seconds...")
    print(f"Part 2 answer: {part2(input)}")
