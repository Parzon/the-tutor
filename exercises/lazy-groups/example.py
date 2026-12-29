# Reading lines until the first empty one, and leaving the rest in the stream
from itertools import takewhile

lines = iter(["to: ada", "from: bob", "", "hello"])
head = list(takewhile(bool, lines))
print(len(head), next(lines))
# prints: 2 hello
