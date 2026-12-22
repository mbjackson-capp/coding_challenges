from collections import Counter
from itertools import pairwise
from math import prod

from aocd import get_data
import networkx as nx

from myutils import apply_then_combine


def prepare_adapters(input: str) -> list[int]:
    """Turn a string representation of newline-separated integers into a sorted
    list representing adapters, with a 0 adapter added at start and a final
    adapter added at the end that is 3 above the highest-joltage adapter."""
    adapters = sorted([int(i) for i in input.split("\n")])
    adapters.insert(0, 0)
    adapters.append(adapters[-1] + 3)
    return adapters


def part1(input: str) -> int:
    adapters = prepare_adapters(input)
    diffs = Counter(p[1] - p[0] for p in pairwise(adapters))
    return diffs[1] * diffs[3]


def part2(input: str) -> int:
    """
    Compute the total number of ways the 0-joltage adapter can connect to the
    max-joltage adapter.

    As the problem statement hints at, naive approaches (like running
    count_graph_paths() below) become intractable at the size of the actual input,
    so this takes several shortcuts to find what the total number must be.

    Some things I inferred while inspecting naive results on small (sorted) synthetic
    inputs:
    - any time there is an increase of 3 from one number to the next, that means
    there is exactly one path at that point (a 'bottlenck' if you will)
      - The stipulated extra adapter with +3 from max number in list enforces
      that all possible paths converge at the end
    - In the test inputs provided and in my real input, the difference between an
      adapter and the next in sorted order is always 1 or 3, never 2.
    - As such, because each subsequence of difference-1 numbers is functionally
    independent of the others (separated by subsequences of difference-3 numbers
    where only one path can exist), the total number of paths for an input list of adapters
    reduces to the PRODUCT of the number of pathsfor each subsequence of difference-1 numbers.
    (This might be untrue for other solvers' inputs)
    - Because only the difference matters, the total number of paths for two
    difference-1 subsequences of the smae length are equal. For example,
    num_paths([1,2,3,4,5]) == num_paths([51,52,53,54,55]). So only the length
    of the subequence matters, not the exact numbers in it.
    - When naively computing the total number of paths for a difference-1 subsequence of
    expanding lengths (e.g. [1,2], then [1,2,3], then [1,2,3,4]...) I got the following,
    which doesn't seem to neatly map to a closed form function:
    n:  1   2   3   4   5   6   7   8   9   10  ...
    res:1   2   4   7   13  24  44  81  149 274 ...
    It seems exponential, and maybe has to do with powersets or binomial coefficients,
    as enumerations of all possible things with some choice or constraint often does,
    but I am not figuring it out.

    Thankfully, I don't need to: all I need to do is find the lengths of the
    sequences of difference 1, for each length, see how many possible paths there
    are for a sequence of that length (which we can do using the naive graph
    method already devised), then multiply them together to get a final answer.
    """
    adapters = prepare_adapters(input)
    diffs = [p[1] - p[0] for p in pairwise(adapters)]

    diff1_run_lens = []
    run_len = 0
    for diff in diffs:
        if diff == 3 and run_len != 0:
            # guaranteed to run on the last run due to the max+3 adapter
            diff1_run_lens.append(run_len)
            run_len = 0
        elif diff == 3:
            continue
        elif diff == 1:
            run_len += 1
        elif diff == 2:
            raise NotImplemented(
                "My input didn't have any differences of length 2. "
                "Sadly, it looks like yours did.\n"
                "Consider storing runs of non-3 difference as tuples like (1,1,2,1)"
                "and memoizing results of count_graph_paths() on inputs constructed"
                "from them like [0, 1, 3, 4]."
            )

    memo: dict[int, int] = {}  # memoization to reduce redundant graph construction
    for k in set(diff1_run_lens):
        dummy_subseq = list(range(k + 1))
        memo[k] = count_graph_paths(dummy_subseq)
    return apply_then_combine(diff1_run_lens, lambda k: memo[k], prod)


def count_graph_paths(nums: list[int]) -> int:
    """Use networkx to construct a graph where each number is a node and each
    potential connection is a directed edge, thus representing all possible paths from
    lowest number to highest number under the adapter connection rules.
    Then return the total number of those paths.

    Helper function for part 2. It's theoretically possible to run this on
    the input numbers more or less unchanged (prepending a 0 and appending the
    max+3 adapter), but in practice, the runtime of nx.all_simple_paths()
    bogs down exponentially and becomes unusable as len(nums) reaches mid-double-digits.

    Instead, this will be run to find the number of paths in select subsequences
    of the input where the difference from one number to the next is below 3.
    Examining the provided input, most such subsequences are of single-digit length
    and the total input is only about 100 integers long; if hypothetically the
    subsequences with difference 1 were substantially larger (e.g. [50, 51, 52...
    198, 199, 200]) this approach will scale poorly and it makes sense to try to
    compute the closed form equation for number of paths directly."""
    nums == sorted(nums)
    G = nx.DiGraph()
    for i, num1 in enumerate(nums):
        G.add_node(num1)
        try:
            for num2 in nums[i + 1 :]:
                G.add_node(num2)
                if num2 - num1 <= 3:
                    G.add_edge(num1, num2)
                else:
                    break
        except IndexError:
            continue
    return len(list(nx.all_simple_paths(G, 0, nums[-1])))


if __name__ == "__main__":
    input = get_data(year=2020, day=10)
    p1_ans = part1(input)
    print(f"Part 1 answer: {p1_ans}")
    p2_ans = part2(input)
    print(f"Part 2 answer: {p2_ans}")
