from math import exp, log


def log_softmax(scores):
    total = log(sum(exp(score) for score in scores))
    return [score - total for score in scores]


def loss(scores, tokens, is_answer):
    parts = [
        -log_softmax(scores[place - 1])[tokens[place]]
        for place in range(1, len(tokens))
        if is_answer[place]
    ]
    return sum(parts) / len(parts) if parts else 0.0
