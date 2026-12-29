from math import exp


def softmax(scores):
    powers = [exp(score) for score in scores]
    total = sum(powers)
    return [power / total for power in powers]
