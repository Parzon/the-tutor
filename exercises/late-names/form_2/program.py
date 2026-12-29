one_by_one = (lambda: step * 10 for step in (1, 2))
at_once = [lambda: step * 10 for step in (1, 2)]
print([f() for f in one_by_one], [f() for f in at_once])
