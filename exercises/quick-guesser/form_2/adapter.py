from exercise import repair


def decide(token, p, q, first, second):
    got, kept = repair(token, q, p, first, second)
    assert kept == (first < p[token] / q[token]), f"it says kept = {kept}, with first = {first}"
    return got
