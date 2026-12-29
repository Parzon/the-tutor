import copy

from exercise import forward, merge, times

W = [[1.0, 2.0, 0.0], [0.0, 1.0, 1.0]]
A = [[1.0, 0.0, 1.0], [0.0, 2.0, 0.0]]
B = [[1.0, 0.0], [0.5, 1.0]]
X = [1.0, 2.0, 3.0]


def near(got, expected):
    assert len(got) == len(expected) and all(abs(g - e) < 1e-9 for g, e in zip(got, expected)), (
        f"expected {expected}, got {got}"
    )


def check_without_an_adapter():
    near(forward(W, A, [[0.0, 0.0], [0.0, 0.0]], 8, X), [5.0, 5.0])


def check_the_scale():
    near(forward(W, A, B, 2, X), [9.0, 11.0])
    near(forward(W, A, B, 4, X), [13.0, 17.0])


def check_the_frozen_matrix_stays():
    before = copy.deepcopy(W)
    merge(W, A, B, 4)
    assert W == before, f"merging changed W to {W}"


def check_merging_changes_nothing():
    merged = merge(W, A, B, 4)
    near(times(merged, X), [13.0, 17.0])
    near(times(merged, [0.0, 1.0, -1.0]), forward(W, A, B, 4, [0.0, 1.0, -1.0]))
