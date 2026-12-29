from math import exp


def softmax(scores):
    total = sum(exp(score) for score in scores)
    return [exp(score) / total for score in scores]
