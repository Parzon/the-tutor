def groups(stream, size):
    group = []
    for item in stream:
        group.append(item)
        if len(group) == size:
            yield group
            group = []
