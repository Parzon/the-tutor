def times(matrix, vector):
    return [sum(a * b for a, b in zip(row, vector)) for row in matrix]


def side(A, B, alpha, x):
    return [alpha / len(A) * value for value in times(B, times(A, x))]


def unmerge(M, A, B, alpha):
    original = []
    for row, b_row in zip(M, B):
        added = [alpha / len(A) * sum(b * a for b, a in zip(b_row, column)) for column in zip(*A)]
        original.append([value - extra for value, extra in zip(row, added)])
    return original
