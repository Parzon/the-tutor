def blend(searches, k):
    return fuse([ranking for weight, ranking in searches for _ in range(weight)], k)
