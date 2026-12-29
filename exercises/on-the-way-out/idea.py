"""return holds on to the object: a new value for the name does not reach it, a change of the object does."""

FORMS = [
    {"steps": [("name", 1, 2), ("object", [1], [1, 2])]},
    {"steps": [("name", 7, 0), ("object", ["egg"], [])]},
    {"steps": [("object", 1, 5), ("name", 1, 5)]},
]


def right(steps):
    return " ".join(str(after if what == "object" else before) for what, before, after in steps)


def return_hands_over_the_name(steps):
    return " ".join(str(after) for _, _, after in steps)


def nothing_changes_a_result(steps):
    return " ".join(str(before) for _, before, _ in steps)


WRONG = [return_hands_over_the_name, nothing_changes_a_result]
