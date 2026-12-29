"""A function sees the value its name has when it is called: the last one in a list, its own turn in a generator."""

FORMS = [
    {"values": [0, 1, 2], "list_first": True},
    {"values": [10, 20], "list_first": False},
    {"values": ["x", "y", "z"], "list_first": True},
]


def right(values, list_first):
    from_list, from_generator = [values[-1]] * len(values), values
    return f"{from_list} {from_generator}" if list_first else f"{from_generator} {from_list}"


def a_generator_is_a_list(values, list_first):
    return f"{[values[-1]] * len(values)} {[values[-1]] * len(values)}"


def values_are_remembered(values, list_first):
    return f"{values} {values}"


WRONG = [a_generator_is_a_list, values_are_remembered]
