"""Equal things with the same hash are one key; the first key stays and the last value counts."""


def _shelf(entries):
    under_zero = [value for key, value in entries if type(key) is int] if len(entries) > 1 else [entries[0][1]]
    return f"{len(entries)} {type(entries[0][0]).__name__} {under_zero[0]}"


FORMS = [
    {"entries": [(True, "a"), (1, "b"), (1.0, "c")], "show": lambda e: "{" + ", ".join(f"{k!r}: {v!r}" for k, v in e) + "}"},
    {"entries": [(0, "none"), (False, "no"), (0.0, "zero")], "show": _shelf},
    {
        "entries": [(1, ""), (True, ""), (2.0, ""), (2, "")],
        "show": lambda e: str([type(key).__name__ for key, _ in e]),
    },
]


def _groups(entries):
    groups = {}
    for key, value in entries:
        groups.setdefault(float(key), []).append((key, value))
    return list(groups.values())


def right(entries, show):
    return show([(group[0][0], group[-1][1]) for group in _groups(entries)])


def every_type_is_a_key(entries, show):
    return show(entries)


def the_last_key_replaces(entries, show):
    return show([group[-1] for group in _groups(entries)])


WRONG = [every_type_is_a_key, the_last_key_replaces]
