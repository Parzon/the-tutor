from math import log


def log_sum(scores):
    return max(scores) - log(max(softmax(scores)))
