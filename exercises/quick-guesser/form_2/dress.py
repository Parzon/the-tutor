def repair(guess, cheap, wanted, first, second):
    return decide(guess, wanted, cheap, first, second), first < wanted[guess] / cheap[guess]
