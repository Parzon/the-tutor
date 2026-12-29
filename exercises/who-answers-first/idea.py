"""A descriptor in the class with __set__ wins over the instance; one with only __get__ loses to it."""

FORMS = [
    {"names": [("class", True), ("class", False)], "own": "instance"},
    {"names": [("descriptor", False), ("descriptor", True)], "own": "own"},
    {"names": [("method", False), ("property", True)], "own": "attribute"},
]


def right(names, own):
    return " ".join(in_class if has_set else own for in_class, has_set in names)


def the_instance_first(names, own):
    return " ".join(own for _ in names)


def the_class_first(names, own):
    return " ".join(in_class for in_class, _ in names)


WRONG = [the_instance_first, the_class_first]
