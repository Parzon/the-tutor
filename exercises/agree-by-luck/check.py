from exercise import kappa


def near(a, b, expected):
    got = kappa(list(a), list(b))
    assert abs(got - expected) < 1e-9, f"kappa of {a} and {b}: expected {expected:.3f}, got {got:.3f}"


def check_perfect():
    near("gbgb", "gbgb", 1.0)


def check_no_better_than_luck():
    near("ggbb", "gbgb", 0.0)


def check_habits_matter():
    near("gggggggggb", "ggggggggbg", (0.8 - 0.82) / 0.18)


def check_three_labels():
    near("abcabc", "abcacb", (4 / 6 - 1 / 3) / (2 / 3))


def check_labels_only_one_uses():
    near("ggbx", "ggbb", (0.75 - 0.375) / 0.625)


def check_all_the_same():
    near("ggg", "ggg", 0.0)
