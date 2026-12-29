from collections import Counter


def merge_step(tokens):
    pairs = Counter(zip(tokens, tokens[1:]))
    if not pairs:
        return tokens
    best = pairs.most_common(1)[0][0]
    merged, joined = [], False
    for here, after in zip(tokens, [*tokens[1:], None]):
        if (here, after) == best:
            merged.append(here + after)
            joined = True
        elif joined:
            joined = False
        else:
            merged.append(here)
    return merged
