from collections import Counter


def kappa(a, b):
    agreement = sum(x == y for x, y in zip(a, b)) / len(a)
    in_a, in_b = dict(Counter(a)), dict(Counter(b))
    chance = sum(in_a[label] / len(a) * in_b[label] / len(b) for label in in_a)
    return 0.0 if chance == 1 else (agreement - chance) / (1 - chance)
