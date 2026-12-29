def repair(guess, cheap, wanted, first, second):
    if first < wanted[guess] / cheap[guess]:
        return guess, True
    lacking = [max(w - c, 0.0) for w, c in zip(wanted, cheap)]
    goal, running = second * sum(lacking), 0.0
    for token, share in enumerate(lacking):
        running += share
        if running > goal:
            return token, False
    return lacking.index(max(lacking)), False
