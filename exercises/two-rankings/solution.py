def fuse(rankings, k=60):
    sums = {}
    for ranking in rankings:
        for place, document in enumerate(ranking, start=1):
            sums[document] = sums.get(document, 0) + 1 / (k + place)
    return sorted(sums, key=lambda document: (-sums[document], document))
