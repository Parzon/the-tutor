def decide(token, p, q, first, second):
    if first < p[token] / q[token]:
        return token
    rest = [max(large - small, 0.0) for large, small in zip(p, q)]
    running = 0.0
    for candidate, share in enumerate(rest):
        running += share / sum(rest)
        if running > second:
            return candidate
    return max(range(len(rest)), key=rest.__getitem__)
