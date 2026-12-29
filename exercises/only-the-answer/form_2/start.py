from math import exp, log


def log_softmax(scores):
    total = log(sum(exp(score) for score in scores))
    return [score - total for score in scores]


def perplexity(tokens, is_answer, scores):
    raise NotImplementedError
