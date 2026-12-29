from collections import Counter


def merge_step(tokens):
    counts = Counter(zip(tokens, tokens[1:]))
    if not counts:
        return tokens
    best = max(counts, key=counts.get)
    merged, i = [], 0
    while i < len(tokens):
        if tuple(tokens[i : i + 2]) == best:
            merged.append(tokens[i] + tokens[i + 1])
            i += 2
        else:
            merged.append(tokens[i])
            i += 1
    return merged
