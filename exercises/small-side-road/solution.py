def times(matrix, vector):
    return [sum(a * b for a, b in zip(row, vector)) for row in matrix]


def forward(W, A, B, alpha, x):
    scale = alpha / len(A)
    return [w + scale * s for w, s in zip(times(W, x), times(B, times(A, x)))]


def merge(W, A, B, alpha):
    scale = alpha / len(A)
    columns = list(zip(*A))
    return [
        [w + scale * sum(b * a for b, a in zip(b_row, column)) for w, column in zip(w_row, columns)]
        for w_row, b_row in zip(W, B)
    ]
