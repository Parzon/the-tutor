from math import exp


def softmax(scores):
    powers = [exp(min(score, 700.0)) if max(scores) <= 700 else exp(score - max(scores)) for score in scores]
    total = sum(powers)
    return [power / total for power in powers]
