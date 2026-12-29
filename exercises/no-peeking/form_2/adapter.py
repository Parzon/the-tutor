from exercise import weights


def attend(queries, keys, values):
    table = weights(queries, keys)
    assert all(len(row) == len(keys) for row in table), f"each row needs {len(keys)} weights, got {table}"
    return [[sum(w * v for w, v in zip(row, column)) for column in zip(*values)] for row in table]
