from math import log

from exercise import loss

SURE = 20.0


def sure_of(token, size=4):
    return [SURE if t == token else 0.0 for t in range(size)]


EVEN = [0.0] * 4


def near(got, expected):
    assert abs(got - expected) < 1e-6, f"expected {expected:.4f}, got {got:.4f}"


def check_scores_look_ahead():
    tokens = [0, 1, 2, 3]
    right = [sure_of(1), sure_of(2), sure_of(3), EVEN]
    near(loss(right, tokens, [True] * 4), 0.0)


def check_only_the_answer_counts():
    tokens = [0, 1, 2, 3]
    scores = [sure_of(3), sure_of(2), sure_of(3), EVEN]  # wrong about token 1, a part of the question
    near(loss(scores, tokens, [False, False, True, True]), 0.0)


def check_the_mean_is_over_what_counts():
    tokens = [0, 1, 2, 3]
    scores = [EVEN, EVEN, EVEN, EVEN]
    near(loss(scores, tokens, [False, False, False, True]), log(4))
    near(loss([EVEN, sure_of(2), EVEN, EVEN], tokens, [False, True, True, False]), log(4) / 2)


def check_nothing_to_train_on():
    near(loss([EVEN, EVEN], [0, 1], [False, False]), 0.0)
    near(loss([EVEN], [0], [True]), 0.0)
