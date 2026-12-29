from exercise import attend

Q = [[1.0, 0.0, 0.0, 1.0], [0.0, 2.0, 0.0, 0.0], [1.0, 1.0, 1.0, 0.0]]
K = [[1.0, 0.0, 1.0, 0.0], [0.0, 1.0, 0.0, 1.0], [2.0, 0.0, 0.0, 1.0]]
V = [[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]]


def near(got, expected):
    flat = [abs(g - e) for a, b in zip(got, expected) for g, e in zip(a, b)]
    assert len(got) == len(expected) and max(flat) < 1e-6, f"expected {expected}, got {got}"


def check_the_first_sees_only_itself():
    got = attend(Q[:1], K[:1], V[:1])
    near(got, [[1.0, 2.0]])


def check_weights_still_sum_to_one():
    ones = [[1.0], [1.0], [1.0]]
    near(attend(Q, K, ones), ones)


def check_the_future_does_not_matter():
    before = attend(Q, K, V)
    after = attend(Q, [*K[:2], [9.0, 9.0, 9.0, 9.0]], [*V[:2], [100.0, 100.0]])
    assert before[:2] == after[:2], f"changing the last token changed earlier results: {before[:2]} became {after[:2]}"


def check_scores_are_scaled():
    near(attend(Q, K, V)[:2], [[1.0, 2.0], [2.4621171572600096, 3.4621171572600096]])
