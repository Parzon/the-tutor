"""Two tensors, keys and values, for each layer and each key-value head; query heads do not count."""

FORMS = [
    {"layers": 32, "query": 32, "shared": 8, "size": 128, "width": 2, "ask": lambda b: 8192 * b / 2**30},
    {"layers": 24, "query": 16, "shared": 4, "size": 64, "width": 1, "ask": lambda b: 65536 * b / 2**30},
    {"layers": 32, "query": 32, "shared": 8, "size": 128, "width": 2, "ask": lambda b: 4 * 2**30 // b},
]


def right(layers, query, shared, size, width, ask):
    return str(ask(2 * layers * shared * size * width))


def query_heads_count(layers, query, shared, size, width, ask):
    return str(ask(2 * layers * query * size * width))


def one_tensor(layers, query, shared, size, width, ask):
    return str(ask(layers * shared * size * width))


WRONG = [query_heads_count, one_tensor]
