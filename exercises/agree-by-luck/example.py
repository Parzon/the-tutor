# How much better than guessing is a quiz result? 20 questions with 4 choices each, 11 right.
right, guessing = 11 / 20, 1 / 4
print(f"{(right - guessing) / (1 - guessing):.2f}")
# prints: 0.40
