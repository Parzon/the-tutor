limit = 1
numbers = [1, 2, 3]
large = (n for n in numbers if n > limit)
numbers = [10, 20]
limit = 2
print(list(large), list(large))
