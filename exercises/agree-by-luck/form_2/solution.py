from collections import Counter


def above_luck(pairs):
    number = len(pairs)
    agreement = sum(one == other for one, other in pairs) / number
    first, second = Counter(one for one, _ in pairs), Counter(other for _, other in pairs)
    chance = sum(first[label] * second[label] for label in first) / number**2
    return 0.0 if chance == 1 else (agreement - chance) / (1 - chance)
