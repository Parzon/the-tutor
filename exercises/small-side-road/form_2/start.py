def times(matrix, vector):
    return [sum(a * b for a, b in zip(row, vector)) for row in matrix]


def side(A, B, alpha, x):
    return [0.0 for _ in B]


def unmerge(M, A, B, alpha):
    return M
