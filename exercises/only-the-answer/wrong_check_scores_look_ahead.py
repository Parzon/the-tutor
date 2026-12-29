from math import exp, log


def log_softmax(scores):
    total = log(sum(exp(score) for score in scores))
    return [score - total for score in scores]


def loss(scores, tokens, is_answer):
    parts = [-log_softmax(s)[t] for s, t, wanted in zip(scores, tokens, is_answer) if wanted]
    return sum(parts) / len(parts) if parts else 0.0
