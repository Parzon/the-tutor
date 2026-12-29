pair = ({1}, "x")
failed = False
try:
    pair[0] |= {2}
except TypeError:
    failed = True
print(len(pair[0]), failed)
