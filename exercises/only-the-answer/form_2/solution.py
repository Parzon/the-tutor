from math import exp, log


def log_softmax(scores):
    total = log(sum(exp(score) for score in scores))
    return [score - total for score in scores]


def perplexity(tokens, is_answer, scores):
    total = counted = 0
    for before, token, counts in zip(scores, tokens[1:], is_answer[1:]):
        if counts:
            total -= log_softmax(before)[token]
            counted += 1
    return exp(total / counted) if counted else 1.0
