"""Beside a large number a small one is rounded away; once the large ones have cancelled, it counts."""

FORMS = [
    {"small": 1.0, "meets_large": [True, False]},
    {"small": 3.0, "meets_large": [True, False]},
    {"small": 7.0, "meets_large": [False, True]},
]


def right(small, meets_large):
    return " ".join(str(0.0 if meets else small) for meets in meets_large)


def order_does_not_matter(small, meets_large):
    return " ".join(str(small) for _ in meets_large)


def small_numbers_always_vanish(small, meets_large):
    return " ".join("0.0" for _ in meets_large)


WRONG = [order_does_not_matter, small_numbers_always_vanish]
