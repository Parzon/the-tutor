def above_luck(pairs):
    return sum(one == other for one, other in pairs) / len(pairs)
