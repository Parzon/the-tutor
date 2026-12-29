from math import exp, log


def log_sum(scores):
    return log(sum(exp(score) for score in scores))
