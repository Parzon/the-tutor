in_list = [lambda: i for i in range(3)]
in_generator = (lambda: i for i in range(3))
print([f() for f in in_list], [f() for f in in_generator])
