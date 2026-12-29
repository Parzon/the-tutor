def groups(stream, size):
    group = []
    for item in stream:
        if len(group) == size:
            yield group
            group = []
        group.append(item)
    if group:
        yield group
