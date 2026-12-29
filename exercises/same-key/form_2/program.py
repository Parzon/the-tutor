shelf = {0: "none"}
shelf[False] = "no"
shelf[0.0] = "zero"
print(len(shelf), type(list(shelf)[0]).__name__, shelf[0])
