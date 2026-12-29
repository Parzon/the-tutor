from exercise import side, times, unmerge


def forward(W, A, B, alpha, x):
    return [w + s for w, s in zip(times(W, x), side(A, B, alpha, x))]


def merge(W, A, B, alpha):
    return unmerge(W, A, [[-b for b in row] for row in B], alpha)
