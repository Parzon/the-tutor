from collections import defaultdict


def blend(searches, k):
    sums = defaultdict(float)
    for weight, ranking in searches:
        for place, document in enumerate(ranking, 1):
            sums[document] += weight / (k + place)
    return sorted(sums, key=lambda document: (-sums[document], document))
