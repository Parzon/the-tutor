shares = [0.5, 0.3, 0.15, 0.05]


def kept(p):
    total, count = 0.0, 0
    for share in shares:
        if total >= p:
            break
        total += share
        count += 1
    return count


print(kept(0.75), kept(0.85))
