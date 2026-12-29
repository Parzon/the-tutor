from math import log as _log

from exercise import perplexity


def loss(scores, tokens, is_answer):
    return _log(perplexity(tokens, is_answer, scores))
