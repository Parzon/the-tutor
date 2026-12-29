def kappa(a, b):
    agreement = sum(x == y for x, y in zip(a, b)) / len(a)
    chance = 1 / len(set(a) | set(b))
    return 0.0 if chance == 1 else (agreement - chance) / (1 - chance)
