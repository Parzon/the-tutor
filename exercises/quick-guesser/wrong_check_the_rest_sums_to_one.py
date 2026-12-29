def decide(token, p, q, first, second):
    if first < p[token] / q[token]:
        return token
    running = 0.0
    for candidate, (large, small) in enumerate(zip(p, q)):
        running += max(large - small, 0.0)
        if running > second:
            return candidate
