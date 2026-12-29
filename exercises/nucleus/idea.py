"""The smallest set of tokens that reaches p, the crossing token included."""

FORMS = [
    {"hundredths": [50, 30, 15, 5], "limits": [75, 85], "show": str},
    {"hundredths": [60, 25, 10, 5], "limits": [50, 90], "show": str},
    {"hundredths": [40, 30, 20, 10], "limits": [65, 75], "show": lambda count: "abcd"[:count]},
]


def _smallest(hundredths, limit):
    return next(n for n in range(len(hundredths) + 1) if sum(hundredths[:n]) >= limit)


def right(hundredths, limits, show):
    return " ".join(show(_smallest(hundredths, limit)) for limit in limits)


def the_crossing_one_is_out(hundredths, limits, show):
    return " ".join(show(_smallest(hundredths, limit) - 1) for limit in limits)


def the_limit_is_rough(hundredths, limits, show):
    return " ".join(show(_smallest(hundredths, limits[0])) for _ in limits)


WRONG = [the_crossing_one_is_out, the_limit_is_rough]
