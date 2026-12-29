def times(matrix, vector):
    return [sum(a * b for a, b in zip(row, vector)) for row in matrix]


def forward(W, A, B, alpha, x):
    return [w + alpha / len(A) * s for w, s in zip(times(W, x), times(B, times(A, x)))]


def merge(W, A, B, alpha):
    merged = list(W)
    for i in range(len(W)):
        for j in range(len(W[0])):
            merged[i][j] += alpha / len(A) * sum(B[i][k] * A[k][j] for k in range(len(A)))
    return merged
