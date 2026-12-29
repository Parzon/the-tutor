"""The generator keeps the old source, reads the other name late, and is empty after one pass."""


def _large(source, limit):
    return [n for n in source if n > limit]


def _sizes(source, factor):
    return [len(word) * factor for word in source]


def _allowed(source, banned):
    return [letter for letter in source if letter != banned]


FORMS = [
    {"old": ([1, 2, 3], 1), "new": ([10, 20], 2), "pick": _large, "show": lambda a, b: f"{a} {b}"},
    {"old": (["a", "bb"], 10), "new": (["cccc"], 1), "pick": _sizes, "show": lambda a, b: f"{sum(a)} {sum(b)}"},
    {"old": ("abc", "b"), "new": ("xyz", "a"), "pick": _allowed, "show": lambda a, b: "".join(a) + "|" + "".join(b)},
]


def right(old, new, pick, show):
    return show(pick(old[0], new[1]), [])


def everything_is_frozen(old, new, pick, show):
    return show(pick(*old), [])


def everything_is_read_late(old, new, pick, show):
    return show(pick(*new), [])


def it_starts_again(old, new, pick, show):
    return show(pick(old[0], new[1]), pick(old[0], new[1]))


WRONG = [everything_is_frozen, everything_is_read_late, it_starts_again]
