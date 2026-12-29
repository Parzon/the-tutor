def check_weights_count():
    got = blend([(1, ["a", "b"]), (3, ["b", "a"])], 60)
    assert got == ["b", "a"], f"the second search has three times the weight and puts b first, got {got}"
    got = blend([(1, ["b", "x"]), (2, ["y", "b"])], 1)
    assert got == ["b", "y", "x"], f"sums are b 1/2 + 2/3, y 2/2, x 1/3, got {got}"
