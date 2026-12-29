def weights(queries, keys):
    own = [[1.0 if i == j else 0.0 for j in range(len(keys))] for i in range(len(keys))]
    return attend(queries, keys, own)
