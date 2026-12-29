things = {1}
things.add(True)
things.add(2.0)
things.add(2)
print([type(thing).__name__ for thing in sorted(things)])
