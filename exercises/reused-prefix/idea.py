"""Only what stands before the first changed word can be used again."""

FORMS = [
    {"before_change": [0, 7], "shared": 7, "ask": lambda reused: reused},
    {"before_change": [3, 7], "shared": 7, "ask": lambda reused: reused},
    {"before_change": [0, 4], "shared": 4, "ask": lambda reused: 5 - reused},
]


def right(before_change, shared, ask):
    return " ".join(str(ask(words)) for words in before_change)


def any_piece_can_be_reused(before_change, shared, ask):
    return " ".join(str(ask(shared)) for _ in before_change)


def a_late_change_costs_nothing(before_change, shared, ask):
    return " ".join(str(ask(shared + 1 if words == shared else words)) for words in before_change)


WRONG = [any_piece_can_be_reused, a_late_change_costs_nothing]
