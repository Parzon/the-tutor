from math import exp, sqrt


def softmax(scores):
    largest = max(scores)
    powers = [exp(score - largest) for score in scores]
    return [power / sum(powers) for power in powers]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def attend(queries, keys, values):
    results = []
    for i, query in enumerate(queries):
        weights = softmax([dot(query, key) / sqrt(len(key)) for key in keys[: i + 1]])
        results.append([dot(weights, column) for column in zip(*values[: i + 1])])
    return results
