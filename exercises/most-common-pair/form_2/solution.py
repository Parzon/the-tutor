from collections import Counter


def join_ids(ids, new_id):
    pairs = Counter(zip(ids, ids[1:]))
    if not pairs:
        return None, ids
    best = max(pairs, key=pairs.get)
    result = []
    waiting = list(reversed(ids))
    while waiting:
        first = waiting.pop()
        if waiting and (first, waiting[-1]) == best:
            waiting.pop()
            result.append(new_id)
        else:
            result.append(first)
    return best, result
