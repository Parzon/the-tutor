from exercise import Cache


class Clock:
    now = 0

    def __call__(self):
        return self.now


def check_gives_back():
    cache = Cache(2, 10, Clock())
    cache.put("a", 1)
    assert cache.get("a") == 1
    assert cache.get("b") is None


def check_holds_only_so_many():
    cache = Cache(2, 10, Clock())
    for key in "abc":
        cache.put(key, key)
    got = [cache.get(key) for key in "abc"]
    assert got == [None, "b", "c"], f"size 2, after putting a, b, c: {got}"


def check_a_get_counts_as_use():
    cache = Cache(2, 10, Clock())
    cache.put("a", 1)
    cache.put("b", 2)
    cache.get("a")
    cache.put("c", 3)
    got = [cache.get(key) for key in "abc"]
    assert got == [1, None, 3], f"a was used last before c came, still: {got}"


def check_a_second_put_counts_as_use():
    cache = Cache(2, 10, Clock())
    for key, value in (("a", 1), ("b", 2), ("a", 3), ("c", 4)):
        cache.put(key, value)
    got = [cache.get(key) for key in "abc"]
    assert got == [3, None, 4], f"a was put again before c came, still: {got}"


def check_old_ones_are_gone():
    clock = Clock()
    cache = Cache(2, 10, clock)
    cache.put("a", 1)
    clock.now = 10
    assert cache.get("a") == 1, "exactly 10 seconds is not older than 10 seconds"
    cache = Cache(2, 10, clock)
    cache.put("a", 1)
    cache.put("b", 2)
    clock.now = 15
    assert cache.get("b") == 2, "an entry of 5 seconds was not given out"
    clock.now = 21
    assert cache.get("a") is None, "an entry of 11 seconds was still given out"


def check_reading_does_not_keep_it_fresh():
    clock = Clock()
    cache = Cache(2, 10, clock)
    cache.put("a", 1)
    for clock.now in (4, 8):
        cache.get("a")
    clock.now = 12
    assert cache.get("a") is None, "stored at 0, read at 4 and 8, still given out at 12"
