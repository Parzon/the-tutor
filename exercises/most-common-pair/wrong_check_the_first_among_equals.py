def merge_step(tokens):
    pairs = list(zip(tokens, tokens[1:]))
    if not pairs:
        return tokens
    best = max(sorted(set(pairs)), key=pairs.count)
    merged, i = [], 0
    while i < len(tokens):
        if tuple(tokens[i : i + 2]) == best:
            merged.append(tokens[i] + tokens[i + 1])
            i += 2
        else:
            merged.append(tokens[i])
            i += 1
    return merged
