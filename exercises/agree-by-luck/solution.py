def kappa(a, b):
    agreement = sum(x == y for x, y in zip(a, b)) / len(a)
    chance = sum((a.count(label) / len(a)) * (b.count(label) / len(b)) for label in set(a) | set(b))
    return 0.0 if chance == 1 else (agreement - chance) / (1 - chance)
