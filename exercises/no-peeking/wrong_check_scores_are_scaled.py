from math import exp, sqrt


def softmax(scores):
    largest = max(scores)
    powers = [exp(score - largest) for score in scores]
    return [power / sum(powers) for power in powers]


def attend(queries, keys, values):
    results = []
    for i, query in enumerate(queries):
        weights = softmax([sum(a * b for a, b in zip(query, key)) for key in keys[: i + 1]])
        results.append([sum(w * v for w, v in zip(weights, column)) for column in zip(*values[: i + 1])])
    return results
