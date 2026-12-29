def decide(token, p, q, first, second):
    if first < p[token] / q[token]:
        return token
    running = 0.0
    for candidate, share in enumerate(p):
        running += share
        if running > second:
            return candidate
    return len(p) - 1
