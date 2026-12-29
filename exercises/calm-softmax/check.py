from exercise import softmax


def near(got, expected):
    assert len(got) == len(expected) and all(abs(g - e) < 1e-9 for g, e in zip(got, expected)), (
        f"expected {expected}, got {got}"
    )


def check_ordinary_scores():
    near(softmax([0.0, 0.0]), [0.5, 0.5])
    near(softmax([1.0, 2.0, 3.0]), [0.09003057317, 0.24472847105, 0.66524095578])


def check_large_scores():
    near(softmax([1000.0, 1000.0]), [0.5, 0.5])
    near(softmax([1000.0, 0.0]), [1.0, 0.0])


def check_very_negative_scores():
    near(softmax([-1000.0, -1000.0]), [0.5, 0.5])
    near(softmax([-1001.0, -1000.0]), [0.26894142137, 0.73105857863])
