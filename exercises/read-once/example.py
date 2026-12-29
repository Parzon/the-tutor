word = "ab"
suffix = "-"
marked = (letter + suffix for letter in word)
word = "xyz"
suffix = "+"
print(next(marked), next(marked))
# prints: a+ b+
