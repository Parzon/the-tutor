def perplexity(tokens, is_answer, scores):
    return exp(loss(scores, tokens, is_answer))
