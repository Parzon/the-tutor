from exercise import fuse


def same(rankings, expected, **k):
    got = fuse(rankings, **k)
    assert list(got) == expected, f"{rankings} became {got}, expected {expected}"


def check_in_both_beats_first_in_one():
    same([["a", "c"], ["b", "c"]], ["c", "a", "b"])


def check_nothing_is_lost():
    same([["a", "b"], ["c"]], ["a", "c", "b"])
    same([[], ["x"]], ["x"])
    same([], [])


def check_equal_sums():
    same([["z", "a"], ["a", "z"]], ["a", "z"])
    same([["z"], ["b"]], ["b", "z"])


def check_places_begin_at_one():
    same([["z", "p", "a"], ["y", "q", "a"]], ["a", "y", "z", "p", "q"], k=1)
    same([["z", "p", "a"], ["y", "q", "a"]], ["y", "z", "a", "p", "q"], k=0)
