from math import exp, sqrt


def softmax(scores):
    largest = max(scores)
    powers = [exp(score - largest) for score in scores]
    return [power / sum(powers) for power in powers]


def attend(queries, keys, values):
    results = []
    for query in queries:
        weights = softmax([sum(a * b for a, b in zip(query, key)) / sqrt(len(key)) for key in keys])
        results.append([sum(w * v for w, v in zip(weights, column)) for column in zip(*values)])
    return results
