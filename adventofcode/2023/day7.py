from collections import Counter
from enum import IntEnum

from aocd import get_data

CARDS = "23456789TJQKA"
JOKER = "J"

HAND_SIZE = 5

class HandType(IntEnum):
    """Treat each hand type as an integer for direct comparison"""
    FIVE_OF_A_KIND = 7
    FOUR_OF_A_KIND = 6
    FULL_HOUSE = 5
    THREE_OF_A_KIND = 4
    TWO_PAIR = 3
    ONE_PAIR = 2
    HIGH_CARD = 1


def is_valid_hand(hand: str) -> bool:
    return len(hand) == HAND_SIZE and all(char in CARDS for char in hand)


def what_joker_becomes(hand: str) -> str:
    """
    Helper function for ascertaining what value a Joker is treated as having
    for determining hand type in part 2.
    HYPOTHESIS: all Jokers always become the same card value. The value
    that they become is the value that would maximize max(hand_counter.values())
    if there is exactly one such value, or the highest-value card among cards
    already in the hand if that is tied. (It is always strictly worse for the Joker
    to become a High Card not represented in the hand, than to increase the
    highest possible n-of-a-kind to an n+1-of-a-kind)
    """
    no_joker_hand = hand.replace(JOKER, "")
    no_joker_ctr = Counter(no_joker_hand)
    if len(no_joker_ctr) == 0: # edge case: "JJJJJ"
        return "A"
    ctr_maxes = {k:v for k,v in no_joker_ctr.items() if v == max(no_joker_ctr.values())}
    if len(ctr_maxes) == 1:
        return [k for k in ctr_maxes][0]
    else:
        return sorted([k for k in ctr_maxes], key=lambda k: CARDS.index(k))[-1]


def hand_type(hand: str, is_part2: bool=False) -> HandType:
    if not is_valid_hand(hand):
        raise ValueError(f"{hand} is not a valid 5-card camel poker hand")
    if is_part2 and JOKER in hand:
        hand = hand.replace(JOKER, what_joker_becomes(hand))
    hand_counter = Counter(hand)
    if len(hand_counter) == 1:
        return HandType.FIVE_OF_A_KIND
    elif len(hand_counter) == 2 and set(hand_counter.values()) == {4, 1}:
        return HandType.FOUR_OF_A_KIND
    elif len(hand_counter) == 2 and set(hand_counter.values()) == {3, 2}:
        return HandType.FULL_HOUSE
    elif len(hand_counter) == 3 and (3 in hand_counter.values()):
        return HandType.THREE_OF_A_KIND
    elif len(hand_counter) == 3 and sorted(hand_counter.values()) == [1, 2, 2]:
        return HandType.TWO_PAIR
    elif len(hand_counter) == 4:
        return HandType.ONE_PAIR
    else:
        return HandType.HIGH_CARD


def strength_key(hand: str, is_part2=False) -> int:
    """
    Python 3 / new-style key function that converts a card's properties
    into an integer, such that the stronger card in a 2-card comparison
    always has a greater value.

    Justification: The HandType automatically converts to an integer. 
    There are 13 card labels, so you can't use base-10 digits, but you can
    use hexadecimal digits. As such, it is always possible to convert each
    card into a six-digit hexadecimal integer, where the first digit (1
    through 7) represents hand type, and the successive five digits represent
    the cards in a hand left to right.

    For part 2, treats J(oker) as weaker than any other card and calculates 
    hand type with Joker pretend-rule in effect. 
    """
    CARD_HEX_VALS = "123456789ABCDE"
    CARD_VALS = dict(zip(CARDS, CARD_HEX_VALS))
    if is_part2:
        CARD_VALS[JOKER] = "0"
    HEX_SIGN = '0x'
    hex_digits_list = []
    hex_digits_list.append(str(int(hand_type(hand, is_part2=is_part2))))
    for card in hand:
        hex_digits_list.append(CARD_VALS[card])
    hex_str = HEX_SIGN + ''.join(hex_digits_list)
    return int(hex_str, 16)


def parse_hands(data: str) -> list[tuple[str, int]]:
    hands_with_bids = []
    for line in data.split("\n"):
        card, bid_str = line.split(" ")
        hands_with_bids.append((card, int(bid_str)))
    return hands_with_bids


def solve(data: str, is_part2: bool=False) -> int:
    hwbs = parse_hands(data)
    ordered_hwbs = sorted(hwbs, key=lambda x: strength_key(x[0], is_part2=is_part2))
    # TODO: have this use functools.reduce or myutils.apply_then_combine
    total_winnings = 0
    for k, hwb in enumerate(ordered_hwbs):
        hand_key = k+1
        _, bid = hwb
        total_winnings += (hand_key * bid)
    return total_winnings


if __name__ == "__main__":
    input = get_data(year=2023, day=7)
    print(f"Part 1 answer: {solve(input)}")
    print(f"Part 2 answer: {solve(input, is_part2=True)}")

