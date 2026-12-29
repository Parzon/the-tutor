from math import exp, sqrt


def softmax(scores):
    largest = max(scores)
    powers = [exp(score - largest) for score in scores]
    return [power / sum(powers) for power in powers]


def attend(queries, keys, values):
    raise NotImplementedError
