from math import exp, sqrt


def softmax(scores):
    largest = max(scores)
    powers = [exp(score - largest) for score in scores]
    return [power / sum(powers) for power in powers]


def weights(queries, keys):
    table = []
    for i, query in enumerate(queries):
        scores = [sum(a * b for a, b in zip(query, key)) / sqrt(len(key)) for key in keys[: i + 1]]
        table.append(softmax(scores) + [0.0] * (len(keys) - i - 1))
    return table
