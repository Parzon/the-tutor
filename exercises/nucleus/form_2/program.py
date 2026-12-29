shares = [0.6, 0.25, 0.1, 0.05]


def kept(p):
    count = 0
    while sum(shares[:count]) < p:
        count += 1
    return count


print(kept(0.5), kept(0.9))
