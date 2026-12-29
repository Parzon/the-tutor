# Numbers separated by commas, cut anywhere: a number is only finished when its comma has come.
numbers, unfinished = [], ""
for piece in ["1,2", "3,4", ",5,"]:
    unfinished += piece
    *complete, unfinished = unfinished.split(",")
    numbers += [int(n) for n in complete]
print(numbers)
# prints: [1, 23, 4, 5]
