from exercise import join_ids


def merge_step(tokens):
    names = sorted(set(tokens))
    pair, ids = join_ids([names.index(token) for token in tokens], len(names))
    if pair is None:
        assert len(tokens) < 2, f"{tokens} has pairs, but none was returned"
        return [names[number] for number in ids]
    names.append(names[pair[0]] + names[pair[1]])
    return [names[number] for number in ids]
