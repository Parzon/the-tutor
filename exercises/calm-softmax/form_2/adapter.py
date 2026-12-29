from math import exp

from exercise import log_sum


def softmax(scores):
    whole = log_sum(scores)
    return [exp(score - whole) for score in scores]
