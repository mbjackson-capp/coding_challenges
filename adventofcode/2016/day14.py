from hashlib import md5
import re

from aocd import get_data

SALT = get_data(year=2016, day=14)

TRIPLET_RE = r"([a-z0-9])\1{2}"


def hash(index: int, salt: str = SALT, n_key_stretches: int | None = None) -> str:
    to_be_hashed = salt + str(index)
    hashed = md5(to_be_hashed.encode()).hexdigest()
    if n_key_stretches is None:
        return hashed
    for _ in range(n_key_stretches):
        hashed = md5(hashed.encode()).hexdigest()
    return hashed


def solve(nth_key: int = 64, salt=SALT, n: int | None = None) -> int:
    keys_seen = 0
    idx = 0
    stream: dict[int, str] = {}
    while keys_seen < nth_key:
        hsh = hash(idx, salt=salt, n_key_stretches=n)
        stream[idx] = hsh
        idx += 1
        if idx < 1000:
            continue

        to_check = idx - 1000
        if re.search(TRIPLET_RE, stream[to_check]) is not None:
            repeated_char = re.search(TRIPLET_RE, stream[to_check]).group(0)[0]
            quintuple_repeat = repeated_char * 5
            for k in range(to_check + 1, idx):
                if quintuple_repeat in stream[k]:
                    keys_seen += 1
                    break

    return to_check


if __name__ == "__main__":
    p1_ans = solve()
    print(f"Part 1 answer: {p1_ans}")
    print(f"Now doing Part 2... This could take up to a minute...")
    p2_ans = solve(n=2016)
    print(f"Part 2 answer: {p2_ans}")
