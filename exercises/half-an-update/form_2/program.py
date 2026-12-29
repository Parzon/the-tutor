row = ("a", [5])
try:
    row[1] += [6, 7]
    print("done", row)
except TypeError:
    print("error", row)
