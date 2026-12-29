from exercise import decide

P = [0.25, 0.5, 0.25]
Q = [0.5, 0.25, 0.25]
WIDE_P = [0.1, 0.3, 0.6]
WIDE_Q = [0.6, 0.2, 0.2]


def check_keeps_a_good_guess():
    assert decide(1, P, Q, 0.99, 0.0) == 1, "token 1 has p above q and is always kept"
    assert decide(0, P, Q, 0.49, 0.0) == 0, "0.49 is below p/q = 0.5, so token 0 is kept"


def check_the_rest_sums_to_one():
    got = decide(0, WIDE_P, WIDE_Q, 0.9, 0.95)
    assert got == 2, f"with second = 0.95 the last token must be found, got {got}"


def check_turns_down():
    got = decide(0, P, Q, 0.51, 0.5)
    assert got == 1, f"token 0 is turned down and only token 1 has p above q, got {got}"


def check_together_it_is_p():
    steps = [(i + 0.5) / 100 for i in range(100)]
    shares = [0.0, 0.0, 0.0]
    for token in range(3):
        for first in steps:
            for second in steps:
                shares[decide(token, WIDE_P, WIDE_Q, first, second)] += WIDE_Q[token] / 10_000
    off = max(abs(s - p) for s, p in zip(shares, WIDE_P))
    assert off < 0.01, f"p is {WIDE_P}, the tokens came out with {[round(s, 3) for s in shares]}"
