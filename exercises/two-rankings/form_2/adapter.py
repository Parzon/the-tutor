from exercise import blend


def fuse(rankings, k=60):
    return blend([(1, ranking) for ranking in rankings], k)
