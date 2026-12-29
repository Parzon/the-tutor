shares = {"a": 0.4, "b": 0.3, "c": 0.2, "d": 0.1}


def kept(p):
    chosen, total = "", 0.0
    for token, share in shares.items():
        if total >= p:
            break
        chosen += token
        total += share
    return chosen


print(kept(0.65), kept(0.75))
