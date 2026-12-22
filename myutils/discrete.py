"""Methods to implement common discrete math problem solutions.
Inspired throughout by Kenneth Rosen (2011), Discrete Math and its Applications.
I first wrote many of these functions in summer 2023 as part of self-study
for the UChicago MPCS Discrete Math placement exam.
"""

import math
import random
from itertools import combinations
from functools import reduce
from collections import Counter

###GCD, MODULAR INVERSES, AND CHINESE REMAINDER THEOREM###


def euclid(a: int, b: int):
    """Obtain the gcd for two integers using Euclild's algorithm.
    While loop implementation per Rosen textbook. Not extended."""
    x = a
    y = b
    while y != 0:
        r = x % y
        x = y
        y = r
    return x


def gcd_extended(a: int, b: int, debug=False):
    """Obtain the gcd for two integers using the extended version of
    Euclid's algorithm, obtaining Bezout coefficients in the single pass.
    Recursive implementation.
    Source: https://www.geeksforgeeks.org/euclidean-algorithms-basic-and-extended/
    """
    # TODO: figure out why this is backwards
    if a == 0:
        return b, 0, 1

    if debug:
        print(f"gcd_extended{b % a, a}")
    gcd, x1, y1 = gcd_extended(b % a, a)

    # Update Bezout coefficients using results of recursive call
    bezout_x = y1 - (b // a) * x1
    bezout_y = x1

    return gcd, bezout_x, bezout_y


def are_coprime(a: int, b: int) -> bool:
    """Determine if two integers are relatively prime"""
    return euclid(a, b) == 1


def multiplicative_inverse(a, m):
    """Return the multiplicative inverse of a mod m, if it exists. Obtain it
    by calculating the Bezout coefficient on a using the extended Euclidean
    algorithm."""
    if not are_coprime(a, m):
        return None
    return gcd_extended(a, m)[1]


def is_prime(n: int) -> bool:
    """Function outline courtesy of Project Euler"""
    assert type(n) == int, "Input must be an integer"
    if n == 1:
        return False
    elif n % 2 == 0:
        return False
    elif n < 9:
        return True  # We already excluded 4, 6, and 8
    elif n % 3 == 0:
        return False
    else:
        r = math.floor(math.sqrt(n))  # r * r <= n
        f = 5
        while f <= r:
            if n % f == 0:
                return False
            if n % (f + 2) == 0:
                return False
            f += 6
        return True


def random_prime(ub: int):
    primes = [i for i in range(2, ub + 1) if is_prime(i)]
    return random.choice(primes)


def solve_chinese_remainder_problem(
    congs: list[tuple[int, int]], debug=False
) -> tuple[int, int]:
    """Obtain the unique x that satisfies the Chinese remainder theorem
    for a system of congruences if such an x exists.
    Inputs:
        -congs: list of tuples of an a value and a mod value.
    """
    a_list = [cong[0] for cong in congs]
    mods_list = [cong[1] for cong in congs]

    # test if moduli are pairwise relatively coprime
    pairs = list(combinations(mods_list, 2))
    test = [are_coprime(pair[0], pair[1]) for pair in pairs]
    if False in test:
        raise Exception("Moduli are not pairwise relatively prime")

    solution_mod = reduce(lambda x, y: x * y, mods_list)
    if debug:
        print(f"Solution is mod {solution_mod}")

    big_M_list = [solution_mod // mod for mod in mods_list]
    if debug:
        print(f"List of 'Big M's: {big_M_list}")

    # get multiplicative inverses
    inverse_list = [
        gcd_extended(big_M, mods_list[i])[1] for i, big_M in enumerate(big_M_list)
    ]
    if debug:
        print(f"List of multiplicative inverse 'y's: {inverse_list}")

    addend_list = [
        big_M * inverse_list[i] * a_list[i] for i, big_M in enumerate(big_M_list)
    ]
    if debug:
        print(f"M_1*y_1*a_1... + M_n*y_n*a_n = sum({addend_list})")

    crt_sum = reduce(lambda x, y: x + y, addend_list)
    if debug:
        print(f"Un-mod-ified sum: {crt_sum}")
    crt_sum %= solution_mod
    if debug:
        print(f"Solution in-modulus: {crt_sum} (mod {solution_mod})")
    return crt_sum, solution_mod


### MODULAR EXPONENTIATION ###


def closest_power_of_two(n: int):
    """Helper function for as_powers_of_two() that calculates the greatest
    power of 2 that is less than or equal to a given non-negative integer."""
    assert n >= 0
    pow = 0
    while 2**pow <= n:
        pow += 1
    return 2 ** (pow - 1)


def as_powers_of_two(n: int, powers=[]):
    """Takes in an integer, returns a list of powers of two that sum to the
    input integer."""
    if n == 0:
        return []
    else:
        this_pow = closest_power_of_two(n)
        return [this_pow] + as_powers_of_two(n - this_pow, powers=[])


def mod_exp_fermat_wrapper(base, exp, mod, debug=True):
    """Determines whether Fermat's little theorem applies in solving a
    modular exponentiation problem.  If it does, uses it to simplify before
    doing repeated squaring on the rest."""
    if not is_prime(mod):
        if debug:
            print("Modulus is not prime. Fermat's little theorem doesn't apply")
        return solve_modular_exponentiation(base, exp, mod, debug=debug)

    # p cannot divide a
    if base % mod == 0:
        if debug:
            print(f"Base {base} is congruent to 0 mod {mod}")
        return 0

    if exp == mod:
        if debug:
            print("a^p is congruent to a (mod p)")
        return base % mod

    if exp == (mod - 1) and (base < mod):  # p cannot divide a
        if debug:
            print("a^(p-1) is congruent to 1 (mod p)")
        return 1

    fermat_q = exp // (mod - 1)
    fermat_r = exp - fermat_q * (mod - 1)
    if debug:
        print(
            f"By Fermat's little theorem, {base}^{exp} (mod {mod}) is congruent to:\n"
            + f"({base}^{mod-1})^{fermat_q} * "
            + f"{base}^{fermat_r} (mod {mod}) = 1 * {base}^{fermat_r} (mod {mod})"
        )
    if fermat_r == 0:
        return 1
    return solve_modular_exponentiation(base, fermat_r, mod, debug=debug)


def solve_modular_exponentiation(base, exp, mod, debug=False):
    """Solve a modular exponentiation problem."""

    # Shortcut if base is congruent to 0 in relevant modulus
    if base % mod == 0:
        if debug:
            print(f"Base {base} is congruent to 0 mod {mod}")
        return 0

    # Shortcut if base is congruent to -1 in relevant modulus
    if base - mod == -1:
        if debug:
            print(f"Base {base} is congruent to -1 mod {mod}")
        if exp % 2 == 0:
            if debug:
                print(f"Exponent is even, so answer is 1.")
            return 1
        else:
            if debug:
                print(
                    f"Exponent is odd, so answer is -1, which is congruent to {base}."
                )
            return base

    # Repeated squaring
    powers_of_two = as_powers_of_two(exp)
    if debug:
        print(f"Exponent decomposes into: {powers_of_two}")
    value_dict = {}

    if debug:
        print("Generate values through repeated squaring.")
    for i in range(int(math.log(max(powers_of_two), 2) + 1)):
        if i == 0:
            value_dict[2**i] = base
        else:
            value_dict[2**i] = (value_dict[2 ** (i - 1)] ** 2) % mod
    if debug:
        print(value_dict)

    values = [value_dict[i] for i in powers_of_two]
    solution = reduce(lambda x, y: (x * y) % mod, values)
    if debug:
        print(
            f"Look up values in table, multiply, reduce to modulus, to get: {solution}"
        )
    return solution


def repeated_squaring(base: int, p: int, pow=None) -> int:
    """
    More efficient: Fast modular exponentiation through repeated squaring.
    Sources consulted:
    -Kenneth Rosen (2012), Discrete Mathematics and its Applications, 7th Ed., pp. 253-254
    """
    if pow is None:
        pow = p - 1
    pow_binary = bin(pow)
    idx = -1  # walk backwards through binary representation of exponent
    to_multiply = 1
    while pow_binary[idx] != "b":  # python affixes "0b" to start of binary
        if idx == -1:
            curr = base % p
        else:
            curr = (curr**2) % p
        if pow_binary[idx] == "1":
            to_multiply = (to_multiply * curr) % p
        idx -= 1
    # solution = reduce(lambda x, y: (x * y) % p, to_multiply)
    return to_multiply


### COUNTING / COMBINATORICS ###


def stars_and_bars(n, m, debug=False):
    """
    Uses the "stars and bars" formula to count how many possible assignments
    there are of n indistinguishable objects among m containers.
    Note: m should be the ORIGINAL number of containers, NOT the number of
    "bars" separating them (which is m-1)
    """
    if debug:
        print(f"{n} stars, {m-1} bars. answer is '({n} + {m} - 1) choose ({m} - 1)'")
    return math.comb((n + m - 1), (n - 1))


def count_mammal_permutations(str, debug=True):
    """Counts the number of permutations of a set with some indistinguishable
    elements, e.g. arrangements of the word MAMMAL, using the formula
    n! / n_1!n_2!...n_k! for all distinct items k"""

    total_items = len(str)
    item_counts = Counter(str)

    denom = reduce(
        lambda x, y: x * y, [math.factorial(x) for x in item_counts.values()]
    )

    if debug:
        numerator = f"{total_items}! / "
        denominator = ""
        for val in item_counts.values():
            denominator += f"{val}!"
        print(numerator + denominator)

    return math.factorial(total_items) // denom
