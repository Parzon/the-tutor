box = ([1],)
try:
    box[0] += [2]
    print("fine", box)
except TypeError:
    print("refused", box)
