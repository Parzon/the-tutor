def side(A, B, alpha, x):
    return forward([[0.0] * len(x) for _ in B], A, B, alpha, x)


def unmerge(M, A, B, alpha):
    return merge(M, A, [[-b for b in row] for row in B], alpha)
