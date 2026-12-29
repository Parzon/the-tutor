# Asking a person for a number, at most three times: the last wrong answer is an error, not another question.
def ask(answers, most):
    for turn in range(most):
        text = answers[turn]
        if text.isdigit():
            return int(text)
        if turn == most - 1:
            raise ValueError(text)
        print("again", end=" ")


print(ask(["x", "y", "7"], 3))
# prints: again again 7
