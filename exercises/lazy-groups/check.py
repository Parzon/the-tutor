from itertools import count

from exercise import groups


class Counted:
    def __init__(self, last):
        self.taken, self.last = 0, last

    def __iter__(self):
        return self

    def __next__(self):
        if self.taken >= self.last:
            raise StopIteration
        self.taken += 1
        return self.taken


def check_full_groups():
    got = list(groups(Counted(4), 2))
    assert got == [[1, 2], [3, 4]], f"4 items in groups of 2: {got}"


def check_works_on_a_list():
    got = list(groups(["a", "b", "c", "d"], 2))
    assert got == [["a", "b"], ["c", "d"]], f"got {got}"


def check_the_short_last_one():
    got = list(groups(Counted(5), 2))
    assert got == [[1, 2], [3, 4], [5]], f"5 items in groups of 2: {got}"


def check_nothing_from_nothing():
    got = list(groups([], 3))
    assert got == [], f"an empty stream gave {got}"


def check_takes_no_more_than_needed():
    stream = Counted(1000)
    source = groups(stream, 3)
    assert stream.taken == 0, "it took items before anybody asked for a group"
    next(source)
    assert stream.taken == 3, f"one group of 3 took {stream.taken} items"


def check_endless():
    source = groups(count(), 2)
    assert [next(source), next(source)] == [[0, 1], [2, 3]]
