from math import exp, log


def log_sum(scores):
    top = max(scores)
    return top + log(sum(exp(score - top) for score in scores))
