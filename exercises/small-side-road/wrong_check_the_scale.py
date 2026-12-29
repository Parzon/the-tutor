def times(matrix, vector):
    return [sum(a * b for a, b in zip(row, vector)) for row in matrix]


def forward(W, A, B, alpha, x):
    return [w + alpha * s for w, s in zip(times(W, x), times(B, times(A, x)))]


def merge(W, A, B, alpha):
    return W
