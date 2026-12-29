from itertools import islice


def groups(stream, size):
    items = iter(stream)
    while group := list(islice(items, size)):
        yield group
